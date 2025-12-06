import numpy as np
import scipy.io.wavfile as wav
import os
from io import BytesIO


def load_audio(audio_data):
    """Load audio from bytes and convert to mono int16."""
    Fs, inputAudio = wav.read(BytesIO(audio_data))
    
    # Stereo-to-Mono conversion
    if inputAudio.ndim == 2:
        audioMono = np.mean(inputAudio, axis=1).astype(inputAudio.dtype)
    else:
        audioMono = inputAudio
    
    # Normalize and convert to int16
    if audioMono.dtype == np.int16:
        audioInt = audioMono
    else:
        audioInt = np.int16(np.round(audioMono * 32768))
    
    return audioInt, Fs


def prepare_payload(file_data, file_extension):
    """
    Prepare payload from any file type.
    Header format:
    - 4 bytes: file size in bytes (uint32)
    - 1 byte: extension length
    - N bytes: extension (ASCII)
    - M bytes: file data
    """
    fileSize = len(file_data)
    ext = file_extension.encode('ascii')
    extLen = len(ext)
    
    if extLen > 255:
        raise ValueError(f'Extension too long: {extLen} bytes (max 255)')
    
    # Build header
    header = bytearray()
    header.extend(np.uint32(fileSize).tobytes())
    header.extend(np.uint8(extLen).tobytes())
    header.extend(ext)
    
    # Convert to bits
    headerBits = np.unpackbits(np.frombuffer(header, dtype=np.uint8))
    fileBits = np.unpackbits(np.frombuffer(file_data, dtype=np.uint8))
    payload = np.concatenate([headerBits, fileBits])
    
    return payload, fileSize, ext.decode('ascii')


def check_capacity(audio, payload, Fs):
    """Check if audio has enough capacity for payload."""
    numSamples = len(audio)
    payloadBits = len(payload)
    
    if payloadBits > numSamples:
        deficit = payloadBits - numSamples
        requiredSamples = payloadBits
        requiredDuration = requiredSamples / Fs
        
        return False, {
            'deficit_bits': int(deficit),
            'deficit_bytes': deficit / 8,
            'required_samples': int(requiredSamples),
            'required_duration': requiredDuration,
            'sample_rate': int(Fs)
        }
    
    utilization = (payloadBits / numSamples) * 100
    return True, {
        'utilization': utilization,
        'capacity_bits': int(numSamples),
        'capacity_bytes': numSamples / 8,
        'payload_bits': int(payloadBits),
        'payload_bytes': payloadBits / 8
    }


def embed_lsb(audio, payload):
    """Embed payload into audio using LSB."""
    audioLSB = audio.copy()
    for i in range(len(payload)):
        audioLSB[i] = (audio[i] & ~1) | payload[i]
    return audioLSB


def extract_payload(stego_audio):
    """Extract payload from stego audio."""
    extractedBits = stego_audio & 1
    
    # Extract header: 4 bytes (file size) + 1 byte (ext length)
    headerSize = (4 + 1) * 8
    headerBits = extractedBits[:headerSize]
    headerBytes = np.packbits(headerBits)
    
    fileSize = int(np.frombuffer(headerBytes[:4].tobytes(), dtype=np.uint32)[0])
    extLen = int(headerBytes[4])
    
    # Extract extension
    extStartBit = headerSize
    extEndBit = extStartBit + extLen * 8
    extBits = extractedBits[extStartBit:extEndBit]
    extBytes = np.packbits(extBits)
    extension = extBytes.tobytes().decode('ascii')
    
    # Extract file data
    dataStartBit = extEndBit
    dataEndBit = dataStartBit + fileSize * 8
    dataBits = extractedBits[dataStartBit:dataEndBit]
    dataBytes = np.packbits(dataBits)
    
    return dataBytes[:fileSize].tobytes(), extension


def create_stego_audio(audio_int, Fs):
    """Convert audio array to WAV bytes."""
    buffer = BytesIO()
    wav.write(buffer, Fs, audio_int)
    buffer.seek(0)
    return buffer.read()
