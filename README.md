# Audio Steganography Web App - v1

A web-based tool for hiding files inside audio files using LSB (Least Significant Bit) steganography.

## Features

- **Embed Mode**: Hide any file type inside a .wav audio file
- **Extract Mode**: Extract hidden files from stego audio
- **Capacity Check**: Automatically validates if audio has enough space
- **Drag & Drop**: Easy file upload interface
- **Universal File Support**: Text, images, PDFs, executables, etc.

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

3. Open browser and navigate to:
```
http://localhost:5000
```

## Usage

### Embedding a File

1. Click "Embed File" tab
2. Upload a .wav audio file (carrier)
3. Upload any file you want to hide (secret)
4. Click "Embed & Download"
5. Download the stego.wav file

### Extracting a File

1. Click "Extract File" tab
2. Upload the stego.wav file
3. Click "Extract & Download"
4. Download the recovered file with original extension

## Security Warning

⚠️ **This tool provides steganography (hiding), not encryption.**

Anyone who suspects hidden data can extract it using the same LSB technique. For sensitive data, encrypt your file before embedding.

## Technical Details

- **Algorithm**: LSB (Least Significant Bit) embedding
- **Audio Format**: WAV (16-bit PCM)
- **Max File Size**: 50MB
- **Capacity**: 1 bit per audio sample

## File Structure

```
v1/
├── app.py              # Flask web server
├── stego_core.py       # Core steganography functions
├── templates/
│   └── index.html      # Web interface
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Limitations

- Only supports .wav audio files
- No encryption (data is hidden but not encrypted)
- File size limited by audio duration
- Mono audio recommended for maximum capacity

## Future Enhancements (v2)

- Password-based encryption
- Support for MP3/other formats
- Batch processing
- Audio quality metrics display
- Progress indicators for large files
