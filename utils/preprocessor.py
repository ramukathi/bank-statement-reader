"""Cleans photos and scans before OCR."""
import cv2
import numpy as np
from PIL import Image

def deskew(gray):
    ink = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                cv2.THRESH_BINARY_INV, 31, 15)
    ink = cv2.dilate(ink, np.ones((1, 25), np.uint8))
    lines = cv2.HoughLinesP(ink, 1, np.pi / 720, 200,
                            minLineLength=gray.shape[1] // 5, maxLineGap=20)
    if lines is None:
        return gray
    angles = [np.degrees(np.arctan2(y2 - y1, x2 - x1)) for x1, y1, x2, y2 in lines.reshape(-1, 4)]
    angles = [a for a in angles if abs(a) < 15]
    if not angles:
        return gray
    h, w = gray.shape
    matrix = cv2.getRotationMatrix2D((w / 2, h / 2), float(np.median(angles)), 1)
    return cv2.warpAffine(gray, matrix, (w, h), flags=cv2.INTER_CUBIC,
                          borderMode=cv2.BORDER_REPLICATE)

def clean(image):
    gray = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)
    width = min(max(gray.shape[1], 1500), 2500)
    if width != gray.shape[1]:
        height = round(gray.shape[0] * width / gray.shape[1])
        gray = cv2.resize(gray, (width, height), interpolation=cv2.INTER_CUBIC)
    gray = deskew(gray)
    background = cv2.medianBlur(cv2.dilate(gray, np.ones((7, 7), np.uint8)), 21)
    gray = cv2.divide(gray, background, scale=255)      # removes shadows
    gray = cv2.bilateralFilter(gray, 5, 40, 40)         # removes noise
    gray = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray)
    return Image.fromarray(gray)