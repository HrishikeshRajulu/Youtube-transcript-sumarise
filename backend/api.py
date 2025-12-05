"""
FastAPI Backend for YouTube Video Summarizer
Provides REST API endpoints for video processing
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pathlib import Path
import uuid
import time
from typing import Optional
import sys
sys.path.append(str(Path(__file__).parent))

from downloader import download_audio
from transcriber import transcribe_audio
from summarizer import summarize_transcript
from config import WORK_DIR

# Initialize FastAPI app
app = FastAPI(
    title="YouTube Video Summarizer API",
    description="Backend API for offline video transcription and summarization",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Storage for job status
jobs = {}


class VideoRequest(BaseModel):
    """Request model for video summarization"""
    url: str = Field(..., description="YouTube video URL")
    stt_model: str = Field(
        default="small", 
        description="Whisper model size: tiny, base, small, medium, large"
    )
    sum_model: str = Field(
        default="sshleifer/distilbart-cnn-12-6",
        description="Summarization model name"
    )
    device: str = Field(default="cpu", description="Device: cpu or cuda")
    detail_level: str = Field(
        default="detailed",
        description="Summary detail level: concise, balanced, or detailed"
    )


class JobStatus(BaseModel):
    """Job status response"""
    job_id: str
    status: str  # pending, downloading, transcribing, summarizing, completed, failed
    progress: int  # 0-100
    message: str
    transcript: Optional[str] = None
    summary: Optional[str] = None
    error: Optional[str] = None
    created_at: float
    completed_at: Optional[float] = None


def process_video(job_id: str, video_request: VideoRequest):
    """
    Background task to process video
    """
    workdir = Path(WORK_DIR) / job_id
    workdir.mkdir(parents=True, exist_ok=True)
    workdir = str(workdir)
    
    try:
        # Update status: Downloading
        jobs[job_id].update({
            "status": "downloading",
            "progress": 10,
            "message": "Downloading audio from YouTube..."
        })
        
        audio_file = download_audio(video_request.url, workdir)
        
        # Update status: Transcribing
        jobs[job_id].update({
            "status": "transcribing",
            "progress": 40,
            "message": "Transcribing audio with Whisper..."
        })
        
        transcript = transcribe_audio(
            audio_file, 
            video_request.stt_model, 
            video_request.device
        )
        
        # Save transcript
        transcript_file = Path(workdir) / "transcript.txt"
        transcript_file.write_text(transcript, encoding='utf-8')
        
        # Update status: Summarizing
        jobs[job_id].update({
            "status": "summarizing",
            "progress": 70,
            "message": "Generating summary..."
        })
        
        summary = summarize_transcript(
            transcript, 
            video_request.sum_model, 
            video_request.device,
            video_request.detail_level
        )
        
        # Save summary
        summary_file = Path(workdir) / "summary.txt"
        summary_file.write_text(summary, encoding='utf-8')
        
        # Update status: Completed
        jobs[job_id].update({
            "status": "completed",
            "progress": 100,
            "message": "Processing completed successfully!",
            "transcript": transcript,
            "summary": summary,
            "completed_at": time.time()
        })
        
    except Exception as e:
        jobs[job_id].update({
            "status": "failed",
            "progress": 0,
            "message": "Processing failed",
            "error": str(e),
            "completed_at": time.time()
        })


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "YouTube Video Summarizer API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health"
    }


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "active_jobs": len([j for j in jobs.values() if j["status"] not in ["completed", "failed"]])
    }


@app.post("/api/summarize", response_model=dict)
async def summarize_video(video_request: VideoRequest, background_tasks: BackgroundTasks):
    """
    Start video summarization job
    
    Returns job_id for status tracking
    """
    # Generate unique job ID
    job_id = str(uuid.uuid4())
    
    # Initialize job status
    jobs[job_id] = {
        "job_id": job_id,
        "status": "pending",
        "progress": 0,
        "message": "Job created, waiting to start...",
        "transcript": None,
        "summary": None,
        "error": None,
        "created_at": time.time(),
        "completed_at": None
    }
    
    # Start background processing
    background_tasks.add_task(process_video, job_id, video_request)
    
    return {"job_id": job_id, "message": "Job started"}


@app.get("/api/status/{job_id}", response_model=JobStatus)
async def get_job_status(job_id: str):
    """
    Get status of a summarization job
    """
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return jobs[job_id]


@app.delete("/api/job/{job_id}")
async def delete_job(job_id: str):
    """
    Delete a job and its data
    """
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Delete job from memory
    del jobs[job_id]
    
    # Optionally delete files
    workdir = Path(WORK_DIR) / job_id
    if workdir.exists():
        import shutil
        shutil.rmtree(workdir)
    
    return {"message": "Job deleted successfully"}


@app.get("/api/jobs")
async def list_jobs():
    """
    List all jobs
    """
    return {
        "total": len(jobs),
        "jobs": [
            {
                "job_id": job["job_id"],
                "status": job["status"],
                "progress": job["progress"],
                "created_at": job["created_at"]
            }
            for job in jobs.values()
        ]
    }


if __name__ == "__main__":
    import uvicorn
    
    print("\n" + "="*60)
    print("🚀 Starting YouTube Video Summarizer Backend API")
    print("="*60)
    print("\n📝 API endpoints:")
    print("  - Health: http://localhost:8000/api/health")
    print("  - Docs: http://localhost:8000/docs")
    print("  - API: http://localhost:8000/api/summarize")
    print("\n" + "="*60 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)

