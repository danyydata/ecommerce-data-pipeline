
import pandas as pd
from pathlib import Path

root_raw=Path.cwd().joinpath("data", "raw")
print(root_raw)

'''
def profile_csv(root_archive):
    ar=Path(root_archive)
    df=pd.read_csv(ar)
    report ={

        "Filename": ar.name,
        "Rows": df.shape[0],
        "Columns": df.shape[1],
        "Data Types": df.dtypes.astype(str).to_dict(),
        "Null percentage": ((df.isnull().sum() / df.shape[0]) * 100).round(2).to_dict(),
        "Duplicated rows": df.duplicated().sum(),
        "Memory usage": df.memory_usage(deep=True).sum()

    }
    return report

def profile_all_files (root_folder):
    folder=Path(root_folder)
    reports=[]

    for a in folder.glob('*.csv'):
        report=profile_csv(a)
        reports.append(report)
    return reports

if __name__ == "__main__":

    all_reports = profile_all_files(root_raw)

    for report in all_reports:
        print("\n" + "=" * 40)
        print(f"FILE: {report['Filename']}")
        print(f"Rows: {report['Rows']}")
        print(f"Columns: {report['Columns']}")
        print(f"Data types: {report['Data Types']}")
        print(f"Null percentage: {report['Null percentage']}")
        print(f"Duplicates: {report['Duplicated rows']}")
        print(f"Memory usage: {report['Memory usage']}")

'''