# 🎥 YouTube Video Summarizer

An AI-powered application that downloads YouTube videos, transcribes them using offline speech-to-text, and generates summaries using offline text summarization models. Everything runs locally without requiring internet connectivity after initial setup.

Built with a modern **microservices architecture** featuring a FastAPI backend and Streamlit frontend, fully containerized with Docker.

## 🌟 Features

- ✅ **Offline Processing**: All AI models run locally without internet dependency
- 🎯 **YouTube Audio Download**: Extract and download audio from any public YouTube video
- 🗣️ **Speech-to-Text**: Transcribe audio using Faster Whisper (offline)
- 📝 **Text Summarization**: Generate concise summaries using DistilBART
- 🏗️ **Microservices Architecture**: Separate frontend and backend services
- 🔄 **RESTful API**: Clean API design with background job processing
- 🐳 **Docker Support**: Full containerization with Docker Compose
- ⚡ **Chunking Support**: Handle long videos efficiently
- 🎨 **Modern Web UI**: Beautiful, responsive Streamlit interface
- 📊 **Real-time Progress**: Track processing status in real-time
- 💾 **Job Management**: View, track, and manage multiple jobs

## 📋 Table of Contents

- [Demo](#-demo)
- [Architecture](#-architecture)
- [Installation](#-installation)
- [Usage](#-usage)
- [Model Selection](#-model-selection)
- [Design Choices](#-design-choices)
- [Challenges Faced](#-challenges-faced)
- [Project Structure](#-project-structure)
- [API Documentation](#-api-documentation)
- [Summary Examples](#-summary-examples)

## 🎬 Demo

**📹 Watch the Application in Action:**

[![YouTube Demo](https://img.shields.io/badge/Watch%20Demo-YouTube-red?style=for-the-badge&logo=youtube)](https://www.youtube.com/watch?v=ADs8tvU2xDc)

**Demo Link:** https://www.youtube.com/watch?v=ADs8tvU2xDc

The demonstration video showcases:
- 🚀 Complete setup and installation process
- 🎯 Running the application with Docker
- 📝 Transcribing and summarizing a YouTube video
- 🎨 Navigating the Streamlit UI
- 📊 Different summary detail levels (Concise, Balanced, Detailed)
- ⚡ Real-time progress tracking
- 📥 Downloading results

## 🏗️ Architecture

The application follows a **microservices architecture** with frontend-backend separation:

```
┌──────────────────────────────────────────────────────────┐
│                    Docker Compose                         │
│  ┌─────────────────────┐      ┌─────────────────────┐   │
│  │   Frontend (8501)   │      │   Backend (8000)    │   │
│  │   ────────────────  │      │   ───────────────   │   │
│  │   Streamlit UI      │─────▶│   FastAPI Server    │   │
│  │   - User Interface  │ HTTP │   - REST API        │   │
│  │   - Input Forms     │ API  │   - Job Queue       │   │
│  │   - Progress UI     │      │   - Background Jobs │   │
│  └─────────────────────┘      └──────────┬──────────┘   │
│                                           │               │
│                                           ▼               │
│                          ┌─────────────────────────────┐ │
│                          │   Processing Pipeline       │ │
│                          │   ───────────────────────   │ │
│                          │   1. Downloader (yt-dlp)   │ │
│                          │   2. Transcriber (Whisper) │ │
│                          │   3. Summarizer (DistilBART)│ │
│                          └─────────────────────────────┘ │
│                                                           │
│  ┌────────────────────────────────────────────────────┐  │
│  │         Shared Volumes                             │  │
│  │  - /shared/models (AI models cache)               │  │
│  │  - /shared/work (Job outputs)                     │  │
│  └────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────┘
```

### System Components

#### Frontend Service (Streamlit)
- **Port**: 8501
- **Purpose**: User interface for video submission and result viewing
- **Features**:
  - URL input and validation
  - Model selection (Whisper size, device)
  - Real-time progress tracking
  - Results display (summary + transcript)
  - Download buttons for outputs

#### Backend Service (FastAPI)
- **Port**: 8000
- **Purpose**: REST API for video processing
- **Endpoints**:
  - `POST /api/summarize` - Submit video for processing
  - `GET /api/status/{job_id}` - Check job status
  - `GET /api/health` - Health check
  - `GET /api/jobs` - List all jobs
  - `DELETE /api/job/{job_id}` - Delete job
- **Features**:
  - Background job processing
  - Job queue management
  - Progress tracking
  - Error handling

#### Processing Modules
1. **Downloader** (`backend/downloader.py`): YouTube audio extraction using yt-dlp
2. **Transcriber** (`backend/transcriber.py`): Speech-to-text using Faster Whisper
3. **Summarizer** (`backend/summarizer.py`): Text summarization using DistilBART
4. **Utils** (`backend/utils.py`): Text processing helpers
5. **Config** (`backend/config.py`): Configuration management

## 💾 Installation

### Prerequisites

- **Docker Desktop** (Recommended) - OR Python 3.11+ for local development
- **4GB+ RAM** recommended
- **~3GB disk space** for AI models
- **Internet connection** for initial model download

### Option 1: Docker Installation (Recommended) 🐳

Docker handles all dependencies automatically!

**Step 1: Install Docker Desktop**
- Download from [docker.com](https://www.docker.com/products/docker-desktop/)
- Install and start Docker Desktop

**Step 2: Clone Repository**
```bash
git clone <repository-url>
cd youtube-summarizer
```

**Step 3: Start the Application**
```bash
docker-compose up --build
```

That's it! The application will:
- Build frontend and backend containers
- Download AI models on first run
- Start services automatically

**Access the application:**
- Frontend UI: http://localhost:8501
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Option 2: Local Development Installation

**Step 1: Clone Repository**
```bash
git clone <repository-url>
cd youtube-summarizer
```

**Step 2: Install Backend Dependencies**
```bash
cd backend
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

pip install -r requirements.txt
```

**Step 3: Install Frontend Dependencies**
```bash
cd ../frontend
pip install -r requirements.txt
```

**Step 4: Download Models (Optional)**

Models will download automatically on first use, or you can pre-download:

```bash
cd ..
python download_models.py
```

**Note**: After initial setup, the application works completely offline.

## 🚀 Usage

### Using Docker (Recommended)

**Start the Application (CPU Mode):**
```bash
docker-compose up
```

**Start with GPU Support (Optional):**
```bash
# Run both CPU and GPU backends simultaneously
docker-compose -f docker-compose.unified.yml up backend backend-gpu frontend frontend-gpu

# CPU Frontend: http://localhost:8501
# GPU Frontend: http://localhost:8502
```

**Note**: GPU support requires:
- NVIDIA GPU
- NVIDIA drivers installed
- Docker with NVIDIA Container Toolkit
- See GPU setup guide in repository for details

**Access the Application:**
1. Open your browser to http://localhost:8501
2. Enter a YouTube video URL
3. Configure settings in the sidebar:
   - **Whisper Model**: Choose accuracy vs speed trade-off (tiny/base/small/medium/large)
   - **Device**: CPU (default) or CUDA (if GPU available)
   - **Summarization Model**: DistilBART (recommended) or BART-large
   - **Summary Detail Level**: Choose how comprehensive the summary should be:
     - **Detailed** (📖): Most comprehensive, ~600 tokens - captures key points with context
     - **Balanced** (⚖️): Moderate detail, ~350 tokens - good balance of brevity and detail
     - **Concise** (⚡): Brief overview, ~200 tokens - quick highlights only
4. Click **"🚀 Summarize Video"**
5. Watch real-time progress with status updates
6. View results with statistics (length, word count, compression ratio)
7. Download summary and transcript as text files!

**Stop the Application:**
```bash
docker-compose down
# Or for unified:
docker-compose -f docker-compose.unified.yml down
```

### Using Local Installation

**Terminal 1 - Start Backend:**
```bash
cd backend
python api.py
```

**Terminal 2 - Start Frontend:**
```bash
cd frontend
streamlit run app.py
```

**Access:**
- Frontend: http://localhost:8501
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Web Interface Features

- **🎯 Simple Input**: Just paste a YouTube URL
- **⚙️ Flexible Settings**: 
  - Choose Whisper model size (tiny to large)
  - Select processing device (CPU/GPU)
  - Pick summarization detail level (concise/balanced/detailed)
  - Choose summarization model (DistilBART/BART-large)
- **📊 Real-time Progress**: Live status updates during processing
- **📈 Summary Statistics**: View length, word count, and compression ratio
- **📝 Dual View**: View both summary and full transcript in tabs
- **⬇️ Downloads**: Save results as text files
- **🔄 Job Management**: Track multiple videos simultaneously
- **✨ Beautiful UI**: Modern, responsive Streamlit design

## 🤖 Model Selection

### Speech-to-Text: Faster Whisper

**Why Faster Whisper?**

I chose `faster-whisper` over the standard OpenAI Whisper for several reasons:

1. **Performance**: 4x faster inference with same accuracy
2. **Memory Efficiency**: Lower memory footprint using CTranslate2
3. **Offline**: Completely offline after model download
4. **Quality**: Maintains OpenAI Whisper's excellent transcription quality
5. **Quantization**: Supports int8 quantization for CPU inference

**Model Size Trade-offs:**

| Model  | Size   | Speed      | Accuracy | Use Case                    |
|--------|--------|------------|----------|-----------------------------|
| tiny   | ~70MB  | Very Fast  | Good     | Quick tests, short videos   |
| base   | ~140MB | Fast       | Better   | General use                 |
| small  | ~470MB | Moderate   | Great    | **Recommended balance**     |
| medium | ~1.5GB | Slow       | Excellent| High accuracy needed        |
| large  | ~3GB   | Very Slow  | Best     | Maximum accuracy            |

### Text Summarization: DistilBART

**Why DistilBART?**

I selected `sshleifer/distilbart-cnn-12-6` as the default summarization model because:

1. **Distillation**: Distilled from BART-large, retaining 95%+ performance at 40% size
2. **Size**: ~300MB vs ~1.6GB for BART-large
3. **Speed**: 2-3x faster inference than full BART
4. **Quality**: Trained on CNN/DailyMail dataset for excellent news-style summarization
5. **Offline**: Fully cached and runs without internet
6. **Chunking**: Handles long documents well with hierarchical summarization

**Alternative Model:**

`facebook/bart-large-cnn` is also supported for users requiring maximum quality at the cost of:
- Larger disk space (~1.6GB)
- Slower inference time
- Higher memory requirements

## 💡 Design Choices

### 1. Modular Architecture

Each component (downloader, transcriber, summarizer) is isolated in its own module. This provides:
- **Maintainability**: Easy to update individual components
- **Testability**: Each module can be tested independently
- **Flexibility**: Swap implementations without affecting others
- **Reusability**: Modules can be used in different contexts

### 2. Chunking Strategy & Detail Levels

For long videos, I implemented a hierarchical summarization approach with configurable detail levels:

1. **Text Chunking**: Split transcript into ~3000 character chunks at sentence boundaries
2. **Partial Summaries**: Summarize each chunk independently with appropriate length
3. **Final Summary**: If multiple chunks, combine and summarize again

**Detail Level Options:**

| Level | Chunk Length | Final Length | Best For |
|-------|--------------|--------------|----------|
| **Detailed** | 100-350 tokens | 200-600 tokens | In-depth understanding, academic use |
| **Balanced** | 60-200 tokens | 100-350 tokens | General use, good overview |
| **Concise** | 30-120 tokens | 60-200 tokens | Quick highlights, time-constrained |

This approach:
- Handles videos of any length
- Respects model token limits (1024 tokens)
- Maintains context and coherence
- Provides better summaries than truncation
- Allows users to choose their preferred level of detail

### 3. Error Handling

Comprehensive error handling throughout:
- URL validation before download
- File existence checks
- Model validation
- Graceful failure with informative messages
- Background job error tracking (web UI)

### 4. Dual Interface

Both CLI and Web UI serve different use cases:
- **CLI**: Automation, scripting, power users
- **Web**: User-friendly, visual feedback, casual users

### 5. Background Processing (Web)

The web interface uses background tasks with job tracking:
- Non-blocking API
- Real-time progress updates
- Multiple concurrent jobs
- Status persistence

## 🔧 Challenges Faced

### Challenge 1: Model Token Limits

**Problem**: Transformer models have maximum token limits (typically 1024 tokens), but video transcripts can be 10,000+ tokens.

**Solution**: Implemented hierarchical chunking strategy that:
1. Splits text into manageable chunks
2. Summarizes each chunk
3. Combines and re-summarizes if needed

This maintains coherence while respecting model limits.

### Challenge 2: Long Processing Times

**Problem**: Processing large videos can take 10+ minutes, risking timeout and poor UX.

**Solution**: 
- Web interface uses background jobs with progress tracking
- CLI shows clear progress messages
- Optimized model selection (distilled models)
- Added early validation to fail fast on invalid inputs

### Challenge 3: Offline Model Management

**Problem**: Models need to be downloaded before offline use, but users might not know how.

**Solution**: Created `download_models.py` script that:
- Interactive model selection
- Clear progress indication
- Validation after download
- Helpful error messages

### Challenge 4: Audio Format Compatibility

**Problem**: Different YouTube videos use various audio codecs that might not be compatible.

**Solution**: Used yt-dlp's `--extract-audio` with explicit WAV conversion:
- Standardizes format for Whisper
- FFmpeg handles codec conversion
- Highest quality audio extraction

### Challenge 5: Memory Management

**Problem**: Loading large models consumes significant RAM.

**Solution**:
- Used quantized models (int8) for CPU
- Smaller distilled models as defaults
- Clear guidance on model size trade-offs
- Lazy model loading (only when needed)

## 📁 Project Structure

```
youtube-summarizer/
├── backend/                    # Backend service (FastAPI)
│   ├── api.py                 # Main FastAPI application
│   ├── downloader.py          # YouTube audio downloader
│   ├── transcriber.py         # Speech-to-text module
│   ├── summarizer.py          # Text summarization module
│   ├── utils.py               # Utility functions
│   ├── config.py              # Configuration management
│   ├── requirements.txt       # Backend dependencies
│   └── Dockerfile             # Backend container config
│
├── frontend/                   # Frontend service (Streamlit)
│   ├── app.py                 # Streamlit web interface
│   ├── requirements.txt       # Frontend dependencies
│   └── Dockerfile             # Frontend container config
│
├── shared/                     # Shared volumes (Docker)
│   ├── models/                # Cached AI models
│   └── work/                  # Job outputs
│       └── [job-id]/          # Per-job folders
│
├── docker-compose.yml         # Docker orchestration (CPU)
├── docker-compose.unified.yml # Docker with CPU+GPU support
├── download_models.py         # Model pre-download script
├── requirements.txt           # Root dependencies
├── README.md                  # This file
└── .gitignore                # Git ignore rules
```

## 📚 API Documentation

The backend exposes a RESTful API documented with OpenAPI/Swagger.

**Interactive API Docs**: http://localhost:8000/docs

### Key Endpoints

#### `POST /api/summarize`
Submit a YouTube video for processing.

**Request:**
```json
{
  "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
  "stt_model": "small",
  "sum_model": "sshleifer/distilbart-cnn-12-6",
  "device": "cpu",
  "detail_level": "detailed"
}
```

**Parameters:**
- `url` (required): YouTube video URL
- `stt_model` (optional): Whisper model size - `tiny`, `base`, `small`, `medium`, `large` (default: `small`)
- `sum_model` (optional): Summarization model name (default: `sshleifer/distilbart-cnn-12-6`)
- `device` (optional): Processing device - `cpu` or `cuda` (default: `cpu`)
- `detail_level` (optional): Summary detail - `concise`, `balanced`, or `detailed` (default: `detailed`)

**Response:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Job started"
}
```

#### `GET /api/status/{job_id}`
Get processing status and results.

**Response:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "progress": 100,
  "message": "Processing completed successfully!",
  "transcript": "Full video transcript text...",
  "summary": "Concise summary of the video...",
  "created_at": 1234567890.0,
  "completed_at": 1234567895.0
}
```

**Status Values:**
- `pending` - Job queued
- `downloading` - Downloading audio from YouTube
- `transcribing` - Converting speech to text
- `summarizing` - Generating summary
- `completed` - Success! Results available
- `failed` - Error occurred (see `error` field)

#### `GET /api/health`
Check if backend is running.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "active_jobs": 2
}
```

#### `GET /api/jobs`
List all jobs.

#### `DELETE /api/job/{job_id}`
Delete a job and its files.

## 🚀 Performance Optimization

### Recommendations for Faster Processing:

1. **Use GPU**: If available, use `--device cuda` for 5-10x speedup
2. **Smaller Models**: Use `tiny` or `base` for quick results
3. **Quantization**: CPU inference uses int8 quantization automatically
4. **Batch Processing**: Web UI can handle multiple videos concurrently

### Expected Processing Times (CPU):

| Video Length | Whisper (small) | Summarization | Total  |
|--------------|----------------|---------------|--------|
| 5 minutes    | ~2 minutes     | ~10 seconds   | ~2 min |
| 15 minutes   | ~5 minutes     | ~20 seconds   | ~5 min |
| 30 minutes   | ~10 minutes    | ~30 seconds   | ~10 min|
| 60 minutes   | ~20 minutes    | ~1 minute     | ~20 min|

*Note: Times vary based on CPU performance. GPU is significantly faster.*

## 🐛 Troubleshooting

### Docker Issues

#### Issue: "Cannot connect to backend"
**Solution**: 
```bash
# Check if containers are running
docker ps

# View logs
docker-compose logs backend
docker-compose logs frontend

# Restart services
docker-compose restart
```

#### Issue: "Port already in use"
**Solution**: 
```bash
# Stop conflicting services
docker-compose down

# Or change ports in docker-compose.yml
ports:
  - "8502:8501"  # Use different host port
```

#### Issue: Models keep re-downloading
**Solution**: Ensure shared volumes are properly mounted:
```bash
# Check volumes
docker volume ls

# Ensure ./shared directory exists
mkdir -p shared/models shared/work
```

### Processing Issues

#### Issue: "CUDA out of memory"
**Solution**: Use CPU mode (default in Docker):
- In frontend UI, select "CPU" device
- Or reduce model size to "tiny" or "base"

#### Issue: "Video download failed"
**Solution**:
1. Verify the YouTube URL is correct and public
2. Check if video has age restrictions
3. Try a different video to test

#### Issue: Slow processing
**Solution**:
1. Use smaller Whisper models (tiny/base)
2. For GPU: Use `docker-compose.unified.yml` with GPU support
3. Ensure adequate system resources (4GB+ RAM)

### Local Development Issues

#### Issue: "Module not found"
**Solution**:
```bash
# Ensure virtual environment is activated
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Reinstall dependencies
pip install -r backend/requirements.txt
pip install -r frontend/requirements.txt
```

#### Issue: "Cannot connect to backend at http://localhost:8000"
**Solution**:
1. Ensure backend is running: `cd backend && python api.py`
2. Check if port 8000 is available
3. Verify no firewall is blocking the connection

### Getting More Help

**View Docker Logs:**
```bash
# All services
docker-compose logs

# Specific service
docker-compose logs backend
docker-compose logs frontend

# Follow logs in real-time
docker-compose logs -f
```

**Check System Resources:**
```bash
# Docker stats
docker stats

# Disk space
docker system df
```

## 📝 Technology Stack

### Backend
- **FastAPI**: Modern, fast web framework for building APIs
- **yt-dlp**: YouTube video/audio download
- **faster-whisper**: Optimized speech-to-text (4x faster than base Whisper)
- **transformers**: Hugging Face text summarization models
- **torch**: Deep learning framework
- **uvicorn**: ASGI server for FastAPI

### Frontend
- **Streamlit**: Rapid web application framework
- **requests**: HTTP client for API communication

### Infrastructure
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration

### AI Models
- **Whisper** (tiny/base/small/medium/large): Speech recognition
- **DistilBART**: Efficient text summarization (distilled BART)

## 🚀 Deployment

### Production Considerations

Before deploying to production:

1. **Security**:
   - Add API authentication (API keys or OAuth)
   - Configure CORS properly (remove `allow_origins=["*"]`)
   - Add rate limiting to prevent abuse
   - Use HTTPS/TLS certificates

2. **Scalability**:
   - Use persistent job storage (Redis/PostgreSQL) instead of in-memory
   - Add load balancing for multiple backend instances
   - Configure resource limits in Docker
   - Consider cloud GPU instances for faster processing

3. **Monitoring**:
   - Add logging (structured logs)
   - Set up health checks
   - Monitor resource usage
   - Track job success/failure rates

4. **Storage**:
   - Use cloud storage (S3, Azure Blob) for job outputs
   - Configure model caching on persistent volumes
   - Implement cleanup policies for old jobs

### Cloud Deployment Options

- **AWS**: ECS/EKS + ECR + S3 + RDS
- **Azure**: Container Instances + Blob Storage + PostgreSQL
- **Google Cloud**: Cloud Run + Cloud Storage + Cloud SQL
- **DigitalOcean**: App Platform + Spaces

## 🤝 Contributing

Contributions are welcome! Areas for improvement:

- [ ] Speaker diarization (identify different speakers)
- [ ] Multi-language support (auto-detect language)
- [ ] Additional summarization models
- [ ] Batch processing multiple videos
- [ ] Export to different formats (PDF, DOCX)
- [ ] Video timeline integration (timestamp-based summaries)
- [ ] WebSocket support for real-time updates
- [ ] Unit and integration tests
- [ ] CI/CD pipeline

## 📄 License

MIT License - feel free to use this project for any purpose.

## 👤 Author

Created as part of a technical assessment demonstrating:
- AI/ML model integration
- Full-stack development
- System design
- Technical documentation

## 🙏 Acknowledgments

- OpenAI for the Whisper model
- Hugging Face for transformer models and infrastructure
- yt-dlp developers for excellent YouTube download tool
- FastAPI for the modern web framework

---

**Need Help?** Open an issue or check the troubleshooting section above.

**Enjoy summarizing! 🎉**

