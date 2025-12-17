import threading
import time
import subprocess
import os
from database import db, Job
from datetime import datetime
import sys

# Global flag to control worker thread
stop_worker = False

def run_worker(app):
    """
    Worker thread function to poll for queued jobs and execute them.
    Needs app context to access DB.
    """
    global stop_worker
    print("Worker thread started...")
    
    while not stop_worker:
        try:
            with app.app_context():
                # Find queued job
                job = Job.query.filter_by(status='queued').order_by(Job.created_at).first()
                
                if job:
                    print(f"Found job {job.id}, starting...")
                    process_job(app, job)
                else:
                    time.sleep(2) # Wait before polling again
        except Exception as e:
            print(f"Worker exception: {e}")
            time.sleep(5)

def process_job(app, job):
    # Update status to running
    job.status = 'running'
    job.started_at = datetime.now()
    
    # Define log file path
    log_dir = os.path.join("storage", "jobs")
    os.makedirs(log_dir, exist_ok=True)
    log_file_path = os.path.join(log_dir, f"{job.id}.log")
    job.log_file = log_file_path
    db.session.commit()

    try:
        # Construct command
        # assuming project dataset is at storage/projects/{id}/dataset/data.yaml
        project_id = job.project_id
        dataset_yaml = os.path.abspath(os.path.join("storage", "projects", str(project_id), "dataset", "data.yaml"))
        
        # Result directory: storage/projects/{id}/runs/{job_id}
        project_dir = os.path.abspath(os.path.join("storage", "projects", str(project_id)))
        run_name = str(job.id)
        
        # We use 'yolo' CLI
        # yolo detect train data=... model=... epochs=... batch=... imgsz=... project=... name=...
        cmd = [
            "yolo", "detect", "train",
            f"data={dataset_yaml}",
            f"model={job.model_name}",
            f"epochs={job.epochs}",
            f"batch={job.batch_size}",
            f"imgsz={job.imgsz}",
            f"device={job.device}",
            f"project={project_dir}/runs",
            f"name={run_name}",
            "exist_ok=True" # overwrite if exists (though job id should be unique)
        ]
        
        print(f"Executing: {' '.join(cmd)}")
        
        with open(log_file_path, "w") as f_log:
            # Write header
            f_log.write(f"Starting job {job.id} at {datetime.now()}\n")
            f_log.write(f"Command: {' '.join(cmd)}\n")
            f_log.write("-" * 50 + "\n")
            f_log.flush()
            
            # Start subprocess
            # We want to stream output to file for SSE reading
            process = subprocess.Popen(
                cmd,
                stdout=f_log,
                stderr=subprocess.STDOUT, # Redirect stderr to stdout
                text=True
            )
            
            # Wait for completion
            return_code = process.wait()
            
            if return_code == 0:
                job.status = 'done'
                f_log.write(f"\nTraining completed successfully at {datetime.now()}\n")
            else:
                job.status = 'failed'
                f_log.write(f"\nTraining failed with code {return_code} at {datetime.now()}\n")
                
    except Exception as e:
        job.status = 'failed'
        with open(log_file_path, "a") as f_log:
             f_log.write(f"\nInternal Worker Error: {str(e)}\n")
        print(f"Job failed with error: {e}")
        
    finally:
        job.finished_at = datetime.now()
        db.session.commit()
