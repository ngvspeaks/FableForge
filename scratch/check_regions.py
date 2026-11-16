import cv2
import numpy as np

img = cv2.imread('storage/christmas_ambience/images/cozy_christmas_cabin.jpg')
h, w = img.shape[:2]

# Let's inspect coordinates on 1376x768
# Window: center area with snowy background
# Fireplace: left area with flames
# Cocoa: on the stump table
# Tree: right side

print(f"Loaded image {w}x{h}")
# Save a debug image with marked regions
debug_img = img.copy()
# Fireplace box
cv2.rectangle(debug_img, (140, 360), (450, 640), (0, 0, 255), 2)
# Window box
cv2.rectangle(debug_img, (680, 130), (1060, 470), (255, 0, 0), 2)
# Cocoa mug
cv2.circle(debug_img, (910, 520), 30, (0, 255, 0), 2)
# Tree area
cv2.rectangle(debug_img, (1020, 50), (1360, 680), (255, 255, 0), 2)

cv2.imwrite('storage/christmas_ambience/images/debug_regions.jpg', debug_img)
print("Saved debug regions to storage/christmas_ambience/images/debug_regions.jpg")

