# YOLO 학습 관리 웹 프로그램 (YOLO Training Web Tool)

본 프로그램은 Windows 내부망 환경에서 YOLOv8 모델 학습을 효율적으로 관리하기 위한 웹 기반 도구입니다. 사용자는 웹 인터페이스를 통해 데이터셋을 업로드하고, 학습 파라미터를 설정하며, 실시간으로 학습 로그를 모니터링할 수 있습니다.

## 주요 기능
- **프로젝트 관리**: 학습 작업을 프로젝트 단위로 생성 및 관리
- **데이터셋 관리**: YOLO 포맷의 ZIP 파일 업로드 지원 (자동 압축 해제 및 구조 정리)
- **학습 설정**: 웹 UI에서 모델 크기, Epochs, Batch Size 등 파라미터 손쉽게 설정
- **실시간 모니터링**: 웹 브라우저에서 학습 로그 실시간 확인 (SSE 방식)
- **이력 관리**: 수행된 모든 학습 Job의 상태와 결과(best.pt) 자동 저장
- **백그라운드 처리**: 학습은 별도 프로세스에서 실행되어 웹 서버의 안정성 보장

## 필수 조건 (Prerequisites)
- **OS**: Windows 10 / 11
- **Python**: 3.10 이상 권장
- **GPU**: NVIDIA GPU (CUDA 지원 권장)

## 설치 및 실행 방법

본 프로젝트는 Python 가상 환경(Virtual Environment) 사용을 권장합니다.

### 1. 소스 코드 다운로드
```bash
git clone <repository-url>
cd YOLO-WebTool
```

### 2. 가상 환경 설정 (venv)
Python 내장 모듈인 `venv`를 사용하여 독립적인 실행 환경을 구성합니다.

```bash
# 가상 환경 생성 (이름: venv)
python -m venv venv

# 가상 환경 활성화
# Windows (Command Prompt)
venv\Scripts\activate.bat

# Windows (PowerShell)
venv\Scripts\Activate.ps1
```

### 3. 라이브러리 설치
가상 환경이 활성화된 상태에서 의존성 패키지를 설치합니다.

```bash
pip install -r requirements.txt
```

### 4. 서버 실행
```bash
python app.py
```
서버가 시작되면 웹 브라우저를 열고 `http://localhost:5000` 으로 접속합니다.

## 사용 가이드

1. **프로젝트 생성**: 메인 화면에서 'New Project'를 클릭하여 프로젝트 이름과 설명을 입력합니다.
2. **데이터셋 업로드**:
   - 프로젝트 상세 화면에서 데이터셋 ZIP 파일을 업로드합니다.
   - **ZIP 파일 구조**: 내부에 `data.yaml` 파일과 `images/`, `labels/` 폴더가 포함되어 있어야 합니다.
3. **학습 시작**:
   - YOLO 모델 종류(Nano, Small 등)와 Epochs, Batch Size 등을 설정하고 'Start Training' 버튼을 누릅니다.
4. **모니터링**:
   - Job 상세 페이지로 이동하여 실시간으로 올라오는 학습 로그를 확인합니다.
5. **결과 확인**:
   - 학습이 완료되면 상태가 'done'으로 변경되며, 결과 파일은 `storage/projects/<id>/runs/<job_id>` 경로에 저장됩니다.

## 폴더 구조
```
YOLO-WebTool/
├── app.py              # 메인 Flask 애플리케이션
├── database.py         # 데이터베이스 모델 (SQLAlchemy)
├── worker.py           # 백그라운드 학습 처리 워커
├── requirements.txt    # 필요 라이브러리 목록
├── templates/          # 웹 UI 템플릿 (HTML)
├── static/             # 정적 리소스
└── storage/            # 데이터 저장소 (자동 생성됨)
    ├── projects/       # 프로젝트별 데이터셋 및 결과물
    └── jobs/           # 학습 로그 파일
```

## 문제 해결 (Troubleshooting)
- **CUDA 관련 오류**: GPU 학습을 위해서는 NVIDIA 드라이버와 호환되는 PyTorch 버전이 설치되어 있어야 합니다. CPU로 학습하려면 설정에서 Device를 'CPU'로 선택하세요.
- **데이터셋 오류**: 업로드한 ZIP 파일 내에 `data.yaml` 파일이 최상위 또는 적절한 위치에 있는지 확인해주세요.
