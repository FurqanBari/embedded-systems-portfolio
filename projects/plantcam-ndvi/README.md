# PlantCam — NDVI Plant-Health Imaging (STEM Street)

Raspberry Pi NoIR camera pipeline that estimates plant health from the NDVI (Normalized Difference Vegetation Index).

- Picamera2 capture at 1920x1088, OpenCV processing
- Contrast stretching (5th–95th percentile) before NDVI computation
- NDVI from blue/red channels (NoIR camera: NIR leaks into blue), colour-mapped with the `fastiecm` lookup table (public NDVI tutorial colormap data)
- Sample NDVI output in `ndvi.png`

Built/taught at STEM Street as an agriculture-technology demonstration.
