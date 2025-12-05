from faster_whisper import WhisperModel
from pathlib import Path
from config import MODELS_DIR


def transcribe_audio(audio_path: str, model_size: str = "small", device: str = "cpu") -> str:
    """
    Transcribe audio using Faster Whisper (offline model)
    
    Args:
        audio_path: Path to audio file
        model_size: Whisper model size (tiny, base, small, medium, large)
        device: Device to use (cpu or cuda)
        
    Returns:
        Transcribed text
        
    Raises:
        FileNotFoundError: If audio file doesn't exist
        RuntimeError: If transcription fails
    """
    # Validate audio file exists
    if not Path(audio_path).exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")
    
    # Validate model size
    valid_models = ["tiny", "base", "small", "medium", "large", "large-v2", "large-v3"]
    if model_size not in valid_models:
        raise ValueError(f"Invalid model size. Choose from: {', '.join(valid_models)}")
    
    # Set compute type based on device
    if device == "cuda":
        compute_type = "float16"
    else:
        compute_type = "int8"
    
    try:
        print(f"Loading Whisper model: {model_size} (device: {device})")
        model = WhisperModel(
            model_size, 
            device=device, 
            compute_type=compute_type,
            download_root=MODELS_DIR
        )
        
        print("Transcribing audio... (this may take a while)")
        segments, info = model.transcribe(
            audio_path, 
            beam_size=5,
            language="en",  # Auto-detect or specify language
            vad_filter=True,  # Voice Activity Detection
        )
        
        # Collect all segments
        full_text = " ".join([seg.text.strip() for seg in segments])
        
        if not full_text.strip():
            raise RuntimeError("Transcription resulted in empty text")
        
        return full_text
        
    except Exception as e:
        raise RuntimeError(f"Transcription failed: {str(e)}")

