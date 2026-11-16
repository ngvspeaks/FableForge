import cv2

img = cv2.imread('storage/european_travel/images/scene_1_swiss_alps.jpg')
h, w = img.shape[:2]

# Crop 3 character medium/close-up shots
# Mia: x from 320 to 680, y from 330 to 760
mia_crop = img[330:760, 320:680]
cv2.imwrite('storage/european_travel/images/debug_mia.jpg', mia_crop)

# Leo: x from 580 to 920, y from 310 to 760
leo_crop = img[310:760, 580:920]
cv2.imwrite('storage/european_travel/images/debug_leo.jpg', leo_crop)

# Sofia: x from 820 to 1200, y from 320 to 760
sofia_crop = img[320:760, 820:1200]
cv2.imwrite('storage/european_travel/images/debug_sofia.jpg', sofia_crop)

print(f"Master image size: {w}x{h}")
print("Saved debug crops for Mia, Leo, Sofia!")

