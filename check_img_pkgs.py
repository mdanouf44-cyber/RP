mods = ['pytesseract','easyocr','cv2','PIL','matplotlib']
for m in mods:
    try:
        __import__(m)
        print(m, 'OK')
    except Exception as e:
        print(m, 'NO', e)
