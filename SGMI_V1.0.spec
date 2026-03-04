# -*- mode: python ; coding: utf-8 -*-
block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        ('assets', 'assets'),
        # 'datos' NO se incluye aqui -- la DB vive junto al .exe
    ],
    hiddenimports=[
    	'tkcalendar',
    	'babel', 'babel.numbers', 'babel.dates',
    	'reportlab', 'reportlab.lib', 'reportlab.lib.colors',
    	'reportlab.lib.pagesizes', 'reportlab.lib.styles',
    	'reportlab.lib.units', 'reportlab.platypus',
    	'reportlab.graphics.barcode',
    	'reportlab.graphics.barcode.code93',
    	'reportlab.graphics.barcode.code128',
    	'reportlab.graphics.barcode.code39',
    	'reportlab.graphics.barcode.usps',
    	'reportlab.graphics.barcode.usps4s',
    	'reportlab.graphics.barcode.qr',
    	'reportlab.graphics.barcode.widgets',
    	'reportlab.graphics.barcode.ecc200datamatrix',
    	'PIL', 'PIL.Image', 'PIL.ImageTk',
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    cipher=block_cipher,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)
exe = EXE(
    pyz, a.scripts, a.binaries, a.zipfiles, a.datas, [],
    name='SGMI_V1.0',
    debug=False,
    strip=False,
    upx=True,
    console=False,
    icon='assets/icono.ico',
)
