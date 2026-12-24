# Registra MPFB, el generador de cuerpos, dentro de Blender sin interfaz.
from taller import TALLER
import sys, os, glob, importlib, bpy
def iniciar():
    dst = os.path.join(bpy.utils.user_resource('EXTENSIONS', create=True), 'user_default')
    os.makedirs(dst, exist_ok=True)
    enlace = os.path.join(dst, 'mpfb')
    if os.path.lexists(enlace): os.remove(enlace)
    os.symlink(glob.glob(TALLER + '/mpfb/*/src/mpfb')[0], enlace)
    import addon_utils
    m = addon_utils.enable('bl_ext.user_default.mpfb', default_set=True)
    S = lambda n, k: getattr(importlib.import_module('bl_ext.user_default.mpfb.' + n), k)
    return S
