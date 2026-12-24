import importlib
for name in ["cv2", "torch", "pandas", "numpy", "matplotlib", "sklearn", "serial", "ultralytics"]:
    module = importlib.import_module(name)
    print(name, getattr(module, "__version__", "Installed"))
import torch
print("GPU available:", torch.cuda.is_available())
print("EcoBot setup completed successfully!")
