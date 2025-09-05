import torch
import numpy as np
from PIL import Image
import cv2
from torchvision import transforms as T, models

# Lazy singleton model so we load only once per process
_MODEL = None
_PREPROCESS = None
_DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
_COLOR_MAP = None

def _build_colormap(n: int, seed: int = 42):
    rng = np.random.default_rng(seed)
    # First color (class 0) often background; still assign a distinct color
    colors = rng.integers(0, 255, size=(n, 3), dtype=np.uint8)
    colors[0] = np.array([0, 0, 0], dtype=np.uint8)  # make background black for clarity
    return colors

def get_model_and_preprocess():
    global _MODEL, _PREPROCESS
    if _MODEL is not None:
        return _MODEL, _PREPROCESS

    # Try weights enum (torchvision >=0.13)
    try:
        weights = models.segmentation.DeepLabV3_ResNet50_Weights.DEFAULT
        model = models.segmentation.deeplabv3_resnet50(weights=weights)
        preprocess = weights.transforms()
    except Exception:
        # Fallback for older versions
        model = models.segmentation.deeplabv3_resnet50(pretrained=True)
        preprocess = T.Compose([
            T.ToTensor(),
            T.Normalize(mean=[0.485, 0.456, 0.406],
                        std=[0.229, 0.224, 0.225]),
        ])

    model.eval().to(_DEVICE)
    _MODEL, _PREPROCESS = model, preprocess
    return _MODEL, _PREPROCESS

def segment_frame_bgr(frame_bgr, overlay_alpha: float = 0.5, return_mask_only: bool = False):
    """Runs semantic segmentation on a single BGR frame.
    Returns a BGR image of the same size (either pure color mask or overlay).
    """
    model, preprocess = get_model_and_preprocess()

    # Convert to RGB PIL, preprocess, run model
    frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
    pil = Image.fromarray(frame_rgb)
    inp = preprocess(pil).unsqueeze(0).to(_DEVICE)

    with torch.no_grad():
        out = model(inp)["out"]  # [1, C, H', W']
        logits = out[0]          # [C, H', W']
        pred = logits.argmax(0).detach().cpu().numpy().astype(np.uint8)

    # Resize prediction to original frame size
    h, w = frame_bgr.shape[:2]
    pred_resized = cv2.resize(pred, (w, h), interpolation=cv2.INTER_NEAREST)

    # Build (or reuse) color map based on number of classes from the logits
    global _COLOR_MAP
    n_classes = logits.shape[0]
    if _COLOR_MAP is None or _COLOR_MAP.shape[0] < n_classes:
        _COLOR_MAP = _build_colormap(n_classes)

    color_mask_rgb = _COLOR_MAP[pred_resized]  # (H, W, 3) in RGB
    color_mask_bgr = cv2.cvtColor(color_mask_rgb, cv2.COLOR_RGB2BGR)

    if return_mask_only:
        return color_mask_bgr

    # Blend with original
    overlay = cv2.addWeighted(frame_bgr, 1.0 - float(overlay_alpha), color_mask_bgr, float(overlay_alpha), 0)
    return overlay
