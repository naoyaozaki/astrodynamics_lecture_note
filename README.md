# 宇宙軌道力学(Astrodynamics)：軌道設計に関する実践講義のためのノートブック

Jupyter Notebook (Python)を用いて，宇宙軌道力学に関する実践的な内容をノートブックをまとめています．航空宇宙工学を専攻する学部生を対象としています．

# Astrodynamics programming exercises

Open a notebook in Google Colab with a Python 3 / CPU runtime. Each notebook is self-contained.

- [01_hohmann](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/01_hohmann.ipynb)
- [02_propagation](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/02_propagation.ipynb)
- [03_stm_correction](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/03_stm_correction.ipynb)
- [04_dynamic_programming](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/04_dynamic_programming.ipynb)
- [05_geo_insertion](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/05_geo_insertion.ipynb)
- [06_midcourse_correction](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/06_midcourse_correction.ipynb)
- [07_orbit_tour](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/07_orbit_tour.ipynb)
- [09_lambert](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/09_lambert.ipynb)
- [10_gravity_assist](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/10_gravity_assist.ipynb)

- [11_direct_single_shooting](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/11_direct_single_shooting.ipynb)

- [12_eigenvalues_stability](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/12_eigenvalues_stability.ipynb) — Part 2: oscillation, drift, and local stability.

Closing exercises: Part 1 — 10_gravity_assist; Part 2 — 06_midcourse_correction; Part 3 — 14_phobos_rendezvous (MMX-inspired Phobos co-orbit insertion). Notebook 09 adds a Lambert transfer exercise. The GEO and dynamic-programming notebooks remain optional examples.

## 従来のノートブック

Google Colab上で動作するJupyter Notebookは，以下のバッジをクリックすることで利用できる：

| 内容 | ノートブック | Google Colab | 
| :--- | :--- | :--- | 
| 高校数学で学ぶ軌道伝播 | propagation_for_highschool.ipynb | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/propagation_for_highschool.ipynb) | 
| 軌道伝播 | propagation.ipynb | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/propagation.ipynb) | 
| 状態遷移行列計算 | state_transition_matrix.ipynb | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/state_transition_matrix.ipynb) | 




# Requirements
 
* python>=3.6,<=3.8 (For `pykep`)
* numpy==1.20.2
* scipy==1.6.2
* matplotlib==3.4.2
* urllib3==1.25.11
* plotly==4.14.3
* pykep==2.6
* spiceypy==4.0.0

`spiceypy`を用いて，天体の軌道歴を取得するためには，Generic Kernelsを読み込む（Furnishする）必要があります．
 
# Usage
 
notebooksフォルダ内の.ipynbファイルを参照してください．

# Note
 
N.A
 
# Author
  
* 作成者：尾崎 直哉
* 所属：JAXA宇宙科学研究所
* E-mail：ozaki.naoya[at]jaxa.jp
 

## MMX-inspired Phobos co-orbit insertion

[Colab notebook 14](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/14_phobos_rendezvous.ipynb) is the current Part 3 closing exercise. [Model, result, and separate visualization code](demos/phobos_rendezvous/README.md). Notebook 13 remains an optional Mars-orbiter example.

Final assignment: choose one closing exercise (10 gravity assist, 06 correction, or 14 Phobos rendezvous), change meaningful parameters, and propose a creative mission. Submit a runnable notebook and a short report containing the goal, changed conditions, trajectory plot, reference comparison, constraint checks, and limitations.

## Earth–Mars transfer-only exercise
[Colab 15](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/15_earth_mars_transfer.ipynb) minimizes arrival excess speed with time/C3 bounds and ends at Mars encounter. It has no capture calculation. Final assignment choices are notebooks 10, 06, 14, or 15. [Model and reproduction](demos/earth_mars_transfer/README.md).
