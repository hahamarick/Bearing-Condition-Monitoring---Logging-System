# -*- mode: python ; coding: utf-8 -*-


block_cipher = None


a = Analysis(['MainWindow.py'],
             pathex=[],
             binaries=[
                (
                    r'C:\Users\admin\AppData\Local\Programs\Python\Python37\Lib\site-packages\pyzbar\libzbar-64.dll',
                    r'.\pyzbar'
                ),
                (
                    r'C:\Users\admin\AppData\Local\Programs\Python\Python37\Lib\site-packages\pyzbar\libiconv.dll',
                    r'.\pyzbar'
                )    
             ],
             datas=[
                (
                    r'C:\Users\admin\AppData\Local\Programs\Python\Python37\Lib\site-packages\pyzbar\libzbar-64.dll',
                    r'pyzbar'
                ),
                (
                    r'C:\Users\admin\AppData\Local\Programs\Python\Python37\Lib\site-packages\pyzbar\libiconv.dll',
                    r'pyzbar'
                )            
             ],
             hiddenimports=[],
             hookspath=[],
             hooksconfig={},
             runtime_hooks=[],
             excludes=[],
             win_no_prefer_redirects=False,
             win_private_assemblies=False,
             cipher=block_cipher,
             noarchive=False)
pyz = PYZ(a.pure, a.zipped_data,
             cipher=block_cipher)

exe = EXE(pyz,
          a.scripts,
          a.binaries,
          a.zipfiles,
          a.datas,  
          [],
          name='軸承線上品質量測',
          debug=False,
          bootloader_ignore_signals=False,
          strip=False,
          upx=True,
          upx_exclude=[],
          runtime_tmpdir=None,
          console=False, 
          icon='G:\\立霸\\立霸程式\\立霸\\ui\\exe_icon.ico',
          disable_windowed_traceback=False,
          target_arch=None,
          codesign_identity=None,
          entitlements_file=None)
