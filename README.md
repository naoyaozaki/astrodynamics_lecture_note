# 宇宙軌道力学(Astrodynamics)：軌道設計に関する実践講義のためのノートブック

Jupyter Notebook (Python)を用いて，宇宙軌道力学に関する実践的な内容をノートブックにまとめています．航空宇宙工学を専攻する学部生を対象としています．

## ノートブック一覧

Google Colabのバナーをクリックすると，各ノートブックを開けます．`notebooks/astrodynamics/`内のノートブックはPython 3 / CPUランタイムを使用し，先頭から順にセルを実行してください．

| 内容 | ノートブック | Google Colab |
| :--- | :--- | :--- |
| 高校数学で学ぶ軌道伝播 | [propagation_for_highschool.ipynb](notebooks/propagation_for_highschool.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/propagation_for_highschool.ipynb) |
| 軌道伝播 | [propagation.ipynb](notebooks/propagation.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/propagation.ipynb) |
| 状態遷移行列計算 | [state_transition_matrix.ipynb](notebooks/state_transition_matrix.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/state_transition_matrix.ipynb) |
| ロケット方程式とホーマン遷移 | [01_hohmann.ipynb](notebooks/astrodynamics/01_hohmann.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/01_hohmann.ipynb) |
| 軌道伝播と速度摂動 | [02_propagation.ipynb](notebooks/astrodynamics/02_propagation.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/02_propagation.ipynb) |
| 状態遷移行列と軌道修正 | [03_stm_correction.ipynb](notebooks/astrodynamics/03_stm_correction.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/03_stm_correction.ipynb) |
| 動的計画法による最短経路探索 | [04_dynamic_programming.ipynb](notebooks/astrodynamics/04_dynamic_programming.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/04_dynamic_programming.ipynb) |
| 静止軌道投入と軌道面変更 | [05_geo_insertion.ipynb](notebooks/astrodynamics/05_geo_insertion.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/05_geo_insertion.ipynb) |
| 月距離への遷移軌道の中間修正 | [06_midcourse_correction.ipynb](notebooks/astrodynamics/06_midcourse_correction.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/06_midcourse_correction.ipynb) |
| 最小ΔVの軌道巡回計画 | [07_orbit_tour.ipynb](notebooks/astrodynamics/07_orbit_tour.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/07_orbit_tour.ipynb) |
| 間接法とプライマーベクトルによる軌道診断 | [08_primer_vector.ipynb](notebooks/astrodynamics/08_primer_vector.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/08_primer_vector.ipynb) |
| Lambert問題による遷移軌道設計 | [09_lambert.ipynb](notebooks/astrodynamics/09_lambert.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/09_lambert.ipynb) |
| 重力アシストによる外惑星への遷移 | [10_gravity_assist.ipynb](notebooks/astrodynamics/10_gravity_assist.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/10_gravity_assist.ipynb) |
| 直接シングルシューティングによる地球–火星遷移 | [11_direct_single_shooting.ipynb](notebooks/astrodynamics/11_direct_single_shooting.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/11_direct_single_shooting.ipynb) |
| 固有値・固有ベクトルと局所的な軌道安定性 | [12_eigenvalues_stability.ipynb](notebooks/astrodynamics/12_eigenvalues_stability.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/12_eigenvalues_stability.ipynb) |
| 火星周回軌道への投入 | [13_mars_orbit_insertion.ipynb](notebooks/astrodynamics/13_mars_orbit_insertion.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/13_mars_orbit_insertion.ipynb) |
| MMXを参考にしたPhobos共軌道への投入 | [14_phobos_rendezvous.ipynb](notebooks/astrodynamics/14_phobos_rendezvous.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/14_phobos_rendezvous.ipynb) |
| 地球–火星遷移の到着双曲線余剰速度の最小化 | [15_earth_mars_transfer.ipynb](notebooks/astrodynamics/15_earth_mars_transfer.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/astrodynamics/15_earth_mars_transfer.ipynb) |

# Requirements

以下は従来のノートブック用の依存関係です．追加ノートブックの実行環境・追加パッケージは，各ノートブック内の説明を参照してください．
 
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
