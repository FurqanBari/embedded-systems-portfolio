clear all
clc
% Load the ECG signal (replace 'ecg_signal.mat' with the actual filename)
load('s0021arem.mat');
ecg_signal = val(1,:); %get 1st row complete

% Add power line noise to the signal
roll_number = 05; % replace with your roll number only last two digits
if roll_number > 10
    f = roll_number;
else
    f = 10 * roll_number;
end

power_line_noise = sin(2 * pi * f * (1:length(ecg_signal))/100000); % assuming a sampling rate of 100,000 Hz
                                        %so wave see prominent and noise have bigger wavelength
power_line_noise = 500*power_line_noise; %for bigger amplitude, so signal take effect

noisy_ecg_signal = ecg_signal + power_line_noise;

% Apply Fourier transform to the noisy signal
fft_noisy_signal = fft(noisy_ecg_signal);

% Design an FIR filter
order = 20; % adjust as needed
fs = 1000; % sampling frequency
f_cutoff = 2; % power line frequency
fir_filter = designfilt('highpassfir', 'FilterOrder', order, 'CutoffFrequency', f_cutoff, 'SampleRate', fs);

% Apply FIR filter in time domain
filtered_time_domain_signal = conv(noisy_ecg_signal, fir_filter.Coefficients);

% Apply FIR filter in frequency domain
filtered_frequency_domain_signal = fft_noisy_signal .* fft(fir_filter.Coefficients, length(noisy_ecg_signal));

% Inverse Fourier Transform to obtain the filtered signal
reconstructed_signal = ifft(filtered_frequency_domain_signal);

% For ECG processing peak detection
[peaks, locations] = findpeaks(reconstructed_signal);


% Plot the reconstructed signal with detected peaks
figure;
plot(reconstructed_signal, 'b', 'LineWidth', 1.5);
hold on;
scatter(locations, peaks, 'r', 'filled');
title('Reconstructed ECG Signal with Detected Peaks');
xlabel('Sample Index');
ylabel('Amplitude');
legend('Reconstructed Signal', 'Detected Peaks');

% Evaluate heart rate in BPM
heart_rate = length(peaks)*20 / (length(reconstructed_signal) / fs) / 60;
disp(['Heart Rate: ', num2str(heart_rate), ' BPM']);
