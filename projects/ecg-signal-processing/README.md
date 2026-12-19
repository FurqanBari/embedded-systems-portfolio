# ECG Signal Processing (Signals & Systems CEP)

MATLAB project on biomedical signal filtering:

- Loads a recorded ECG signal, adds synthetic power-line interference
- Designs an FIR high-pass filter and applies it in both time domain (convolution) and frequency domain (FFT multiplication)
- Reconstructs the cleaned signal via IFFT, detects R-peaks with `findpeaks`, and estimates heart rate in BPM

`ecg_filtering.m` is the analysis script. The ECG dataset (`.mat`) is not redistributed.
