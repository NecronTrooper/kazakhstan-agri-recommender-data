"""
Скрипт 18 - чувствительность климатических признаков к размеру окна вокруг райцентра
====================================================================================
Повторяет расчёт скрипта 13 с другими значениями WINDOW по уже скачанному кэшу ERA5-Land.
Основной датасет не меняется: результаты пишутся в папку --out.

  python 18_era5_window_sensitivity.py --out <папка> --windows 0.1,0.2,0.5

Запускать из корня репозитория сбора данных (пути output/... относительные).
"""

import argparse
import glob
import importlib.util
import os

import pandas as pd

_spec = importlib.util.spec_from_file_location("era13", "13_era5_districts.py")
era13 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(era13)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--windows", default="0.1,0.2,0.5")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    coords = pd.read_csv(os.path.join(era13.OUTPUT_DIR, "12_district_coords.csv"))
    coords = coords.drop_duplicates(["region", "district_key"])
    paths = sorted(glob.glob(os.path.join(era13.CACHE_DIR, "era5_*.nc")))
    datasets = [era13.read_year(p) for p in paths]

    for w in [float(x) for x in a.windows.split(",")]:
        era13.WINDOW = w
        monthly = pd.concat([era13.convert_units(era13.monthly_for_districts(ds, coords)) for ds in datasets],
                            ignore_index=True)
        feats = era13.build_features(monthly).round(4)
        name = f"era5_features_w{int(round(w * 10)):02d}.csv"
        feats.to_csv(os.path.join(a.out, name), index=False, encoding="utf-8")
        print(f"window {w}: {feats.shape} -> {name}")


if __name__ == "__main__":
    main()
