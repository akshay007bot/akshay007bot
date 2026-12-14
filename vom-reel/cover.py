"""Reel cover (1080x1920) — title frame, fully settled, with Instagram 3:4 grid-safe layout."""
import cv2, os, build_reel as b
fr = b.render(int(5.7 * b.FPS))
cv2.imwrite(os.path.join(b.OUT, 'VOM_The_Standard_Cover.jpg'), b.to8(fr), [cv2.IMWRITE_JPEG_QUALITY, 95])
print('cover ok')
