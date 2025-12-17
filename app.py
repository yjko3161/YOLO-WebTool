import os
import threading
import time
from flask import Flask, render_template, request, jsonify, Response, send_file
from database import db, Project, Job
from worker import run_worker
import shutil

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///yolo_tool.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Start worker thread
worker_thread = None

def start_worker():
    global worker_thread
    if worker_thread is None:
        worker_thread = threading.Thread(target=run_worker, args=(app,), daemon=True)
        worker_thread.start()

# Init logic moved to main or handled via app factory if needed
# @app.before_first_request removed as it is deprecated in Flask 2.3+

# --- Routes ---

@app.route('/')
def index():
    projects = Project.query.order_by(Project.created_at.desc()).all()
    return render_template('index.html', projects=projects)

@app.route('/project/create', methods=['GET', 'POST'])
def create_project():
    if request.method == 'POST':
        name = request.form.get('name')
        desc = request.form.get('description')
        if name:
            new_project = Project(name=name, description=desc)
            db.session.add(new_project)
            db.session.commit()
            
            # Create project directory
            os.makedirs(os.path.join("storage", "projects", str(new_project.id), "dataset"), exist_ok=True)
            
            return jsonify({'status': 'success', 'id': new_project.id})
    return render_template('create_project.html')

@app.route('/project/<int:project_id>')
def project_detail(project_id):
    project = Project.query.get_or_404(project_id)
    return render_template('project_detail.html', project=project)

@app.route('/project/<int:project_id>/upload_dataset', methods=['POST'])
def upload_dataset(project_id):
    # Simplistic upload handling for now
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file:
        project_dir = os.path.join("storage", "projects", str(project_id))
        dataset_dir = os.path.join(project_dir, "dataset")
        
        # Save zip
        zip_path = os.path.join(dataset_dir, "dataset.zip")
        file.save(zip_path)
        
        # Unzip (using shutil)
        try:
            shutil.unpack_archive(zip_path, dataset_dir)
            # Basic validation: check for data.yaml
            if not os.path.exists(os.path.join(dataset_dir, "data.yaml")):
                 # Create a dummy data.yaml if not exists for testing? 
                 # Or return error. For now, let's assume user uploads valid structure or we create default
                 pass 
        except Exception as e:
            return jsonify({'error': str(e)}), 500
            
        return jsonify({'status': 'success'})

@app.route('/project/<int:project_id>/train', methods=['POST'])
def create_job(project_id):
    data = request.json
    new_job = Job(
        project_id=project_id,
        model_name=data.get('model', 'yolov8n.pt'),
        epochs=int(data.get('epochs', 10)),
        batch_size=int(data.get('batch_size', 16)),
        imgsz=int(data.get('imgsz', 640)),
        device=data.get('device', 'cpu') # Default to cpu if not specified
    )
    db.session.add(new_job)
    db.session.commit()
    return jsonify({'status': 'success', 'job_id': new_job.id})

@app.route('/job/<int:job_id>')
def job_detail(job_id):
    job = Job.query.get_or_404(job_id)
    return render_template('job_detail.html', job=job)

@app.route('/job/<int:job_id>/stream')
def stream_logs(job_id):
    def generate():
        job = Job.query.get(job_id)
        if not job or not job.log_file or not os.path.exists(job.log_file):
            yield "data: Waiting for logs...\n\n"
            return

        with open(job.log_file, "r") as f:
            # Go to end for new logs? Or read from start?
            # For simplicity, read from start
            while True:
                line = f.readline()
                if line:
                    yield f"data: {line.strip()}\n\n"
                else:
                    # check if job is finished
                    db.session.refresh(job)
                    if job.status in ['done', 'failed']:
                        break
                    time.sleep(1)
    return Response(generate(), mimetype='text/event-stream')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    # On Windows, spawning threads/processes can be tricky with reloading. 
    # Use debug=False or use_reloader=False for worker stability during dev
    start_worker()
    app.run(debug=True, use_reloader=False, host='0.0.0.0', port=5000)
