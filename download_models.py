"""
Script to download and cache models before first use
This ensures offline functionality
"""
import sys
from pathlib import Path
from faster_whisper import WhisperModel
from transformers import pipeline


def download_whisper_model(model_size: str = "small"):
    """Download Whisper model"""
    print(f"\n📥 Downloading Whisper model: {model_size}")
    print("-" * 60)
    
    try:
        model = WhisperModel(
            model_size,
            device="cpu",
            compute_type="int8",
            download_root="./models"
        )
        print(f"✓ Whisper {model_size} model downloaded successfully!")
        return True
    except Exception as e:
        print(f"✗ Failed to download Whisper model: {e}")
        return False


def download_summarization_model(model_name: str = "sshleifer/distilbart-cnn-12-6"):
    """Download summarization model"""
    print(f"\n📥 Downloading Summarization model: {model_name}")
    print("-" * 60)
    
    try:
        summarizer = pipeline(
            "summarization",
            model=model_name,
            device=-1,
            model_kwargs={"cache_dir": "./models"}
        )
        # Test with dummy text
        summarizer("This is a test sentence.", max_length=50, min_length=10)
        print(f"✓ Summarization model downloaded successfully!")
        return True
    except Exception as e:
        print(f"✗ Failed to download summarization model: {e}")
        return False


def main():
    """Main function to download all models"""
    print("\n" + "="*60)
    print("🤖 Model Download Script")
    print("="*60)
    print("\nThis will download the required models for offline use.")
    print("Models will be cached in the './models' directory.")
    print("\n⚠️  Note: This may take several minutes and requires ~2-3 GB of disk space.")
    print("="*60)
    
    # Create models directory
    Path("./models").mkdir(exist_ok=True)
    
    # Ask user for model sizes
    print("\n📊 Whisper Model Options:")
    print("  - tiny   : ~70 MB  (fastest, least accurate)")
    print("  - base   : ~140 MB (good balance)")
    print("  - small  : ~470 MB (recommended)")
    print("  - medium : ~1.5 GB (very accurate)")
    print("  - large  : ~3 GB   (best accuracy)")
    
    whisper_model = input("\nChoose Whisper model [small]: ").strip() or "small"
    
    print("\n📊 Summarization Model Options:")
    print("  - sshleifer/distilbart-cnn-12-6 (recommended, ~300 MB)")
    print("  - facebook/bart-large-cnn (larger, more accurate, ~1.6 GB)")
    
    sum_model = input("\nChoose Summarization model [distilbart]: ").strip()
    if not sum_model or sum_model.lower() == "distilbart":
        sum_model = "sshleifer/distilbart-cnn-12-6"
    elif sum_model.lower() == "bart":
        sum_model = "facebook/bart-large-cnn"
    
    print("\n" + "="*60)
    print("Starting downloads...")
    print("="*60)
    
    # Download models
    success = True
    
    success = download_whisper_model(whisper_model) and success
    success = download_summarization_model(sum_model) and success
    
    # Final status
    print("\n" + "="*60)
    if success:
        print("✅ All models downloaded successfully!")
        print("\nYou can now run the application offline:")
        print("  CLI:  python app.py <youtube_url>")
        print("  Web:  python web_app.py")
    else:
        print("❌ Some models failed to download.")
        print("Please check your internet connection and try again.")
        sys.exit(1)
    print("="*60 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Download interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        sys.exit(1)

