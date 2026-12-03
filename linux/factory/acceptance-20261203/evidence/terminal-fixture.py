# Reproduce terminal display with the real selector, no disks.
import importlib.util
import pathlib
source = pathlib.Path(__file__).resolve().parents[1]/'profiles/prometeo-profiles.py'
spec = importlib.util.spec_from_file_location('pf', source)
pf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pf)
print(pf.pf_choose(['Preparar USB | Verbatim STORE N GO | 32 GB (fixture)', 'Salir']))
