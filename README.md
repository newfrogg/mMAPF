# MMAPF — MAPF Quy mô lớn: PIBT, LaCAM* và Lifelong MAPD

> Bài tập lớn môn **Giải thuật Nâng cao (CO5115)** — Chủ đề 10.
> Báo cáo hoàn chỉnh: [report/main.pdf](report/main.pdf) | Tài liệu chi tiết: [docs/](docs/)

---

## 1. Mô tả vấn đề

Dự án cài đặt bằng **C++17** và đánh giá thực nghiệm các thuật toán điều phối đa tác tử trên lưới ô vuông 4 hướng (di chuyển sang ô kề hoặc đứng yên, cấm va chạm *vertex conflict* và *edge-swap conflict*):

- **One-Shot MAPF:** Đưa $N$ tác tử từ cấu hình xuất phát $S$ tới cấu hình đích $G_{\mathrm{goal}}$ sao cho tối thiểu hóa **Sum-of-Costs (SoC)** và **makespan**.
- **Lifelong MAPD (mở rộng):** Robot vận hành liên tục trên bản đồ kho (`warehouse.map`), nhận các đơn hàng lấy--giao phát sinh theo thời gian nhằm tối đa hóa **throughput** và giảm **service time**.

| Phân hệ / Chuẩn đối chiếu | Vị trí | Nội dung chính |
|---|---|---|
| **PIBT + Swap Trick (`tv1`)** | `src/tv1/` | Lõi dùng chung `tv1_core` (bản đồ, BFS ngược, bước PIBT) và bộ giải PIBT one-shot |
| **LaCAM (`tv2`)** | `src/tv2/` | Tìm kiếm không gian cấu hình hai tầng kết hợp Zobrist hashing và profiler |
| **Lifelong MAPD (`tv3`)** | `src/tv3/` | Vòng lặp điều phối liên tục, gán đơn tại quầy và bộ kiểm định nhật ký đơn hàng |
| **Chuẩn đối chiếu (`external/`)** | `external/` | Git submodules bản gốc để so sánh: `pibt2` (PIBT, PIBT-MAPD, Token Passing), `lacam3` (LaCAM*), `EECBS` |

---

## 2. Yêu cầu cài đặt

- **Hệ điều hành:** Linux / WSL2 (đã kiểm thử trên Ubuntu 24.04, RAM $\ge 8$~GB; khuyến nghị biên dịch `-j2` và chạy benchmark tuần tự).
- **Trình biên dịch & công cụ C++:** `g++ >= 11` (hỗ trợ C++17, đã kiểm thử `g++ 13.3.0`), `CMake >= 3.16` (kiểm thử `4.4.4`), `/usr/bin/time` (đo Peak RSS).
- **Thư viện C++:** `libboost-all-dev` (bắt buộc cho `external/EECBS`, kiểm thử `Boost 1.83.0`); `nlohmann/json` (`3.12.0`) đã có sẵn trong repo.
- **Python:** `Python >= 3.10` (kiểm thử `3.12.3`) và các gói trong [requirements.txt](requirements.txt) (`numpy>=1.24`, `pandas>=2.0`, `matplotlib>=3.7`, `scipy>=1.10`, `pyyaml>=6.0`).

```bash
# Clone kèm đầy đủ submodules
git clone --recursive <repo-url>
cd MMAPF

# Cài thư viện hệ thống (Ubuntu/Debian) và Python
sudo apt-get update && sudo apt-get install -y build-essential cmake libboost-all-dev time
pip install -r requirements.txt
```

---

## 3. Biên dịch & Kiểm thử đơn vị

### Các phân hệ tự cài (`src/tv1`, `src/tv2`, `src/tv3`)

```bash
cmake -B src/tv1/build -S src/tv1 -DCMAKE_BUILD_TYPE=Release && cmake --build src/tv1/build -j2
ctest --test-dir src/tv1/build --output-on-failure

cmake -B src/tv2/build -S src/tv2 -DCMAKE_BUILD_TYPE=Release && cmake --build src/tv2/build -j2
ctest --test-dir src/tv2/build --output-on-failure

cmake -B src/tv3/build -S src/tv3 -DCMAKE_BUILD_TYPE=Release && cmake --build src/tv3/build -j2
ctest --test-dir src/tv3/build --output-on-failure
```

### Các bộ giải đối chiếu (`external/`)

```bash
# external/pibt2
cmake -B external/pibt2/build -S external/pibt2 \
  -DCMAKE_POLICY_VERSION_MINIMUM=3.5 -DCMAKE_CXX_FLAGS="-include cstring -include cstdint"
cmake --build external/pibt2/build -j2 --target mapf mapd

# external/lacam3
cmake -B external/lacam3/build -S external/lacam3 -DCMAKE_POLICY_VERSION_MINIMUM=3.5
cmake --build external/lacam3/build -j2 --target main

# external/EECBS
cmake -B external/EECBS/build -S external/EECBS -DCMAKE_BUILD_TYPE=Release
cmake --build external/EECBS/build -j2
```

---

## 4. Cách chạy lại Benchmark

```bash
# 1. Smoke test nhanh toàn bộ pipeline
python3 benchmarks/run_all.py --smoke && python3 benchmarks/analyze_and_plot.py

# 2. Chạy đầy đủ E1--E4 theo benchmarks/config.yaml
python3 benchmarks/run_all.py --exp all && python3 benchmarks/analyze_and_plot.py

# Hoặc chạy riêng từng nhóm thí nghiệm (có thể thêm --skip-existing)
python3 benchmarks/run_all.py --exp exp1_scalability   # E1: Scalability (100..1.000 agent)
python3 benchmarks/run_all.py --exp exp2_ablation      # E2: Swap Trick ablation
python3 benchmarks/run_all.py --exp exp2_sensitivity   # E2: LaCAM* 1s vs 10s
python3 benchmarks/run_all.py --exp exp3_gap           # E3: Optimality gap vs EECBS (w=1.0)
python3 benchmarks/run_all.py --exp exp4_lifelong_mapd # E4: Lifelong MAPD trên warehouse.map

# 3. Đối chiếu A/B trực tiếp với bản tham chiếu
python3 benchmarks/compare_with_reference.py \
  --ref pibt2_pibt --ours-cmd "src/tv1/build/pibt {instance}" --ours-name tv1_pibt \
  --map random-32-32-10 --ns 10,20 --seeds 1,2,3 --time-limit 1
```

**Kết quả sau khi chạy:**
- `benchmarks/results/summary.csv`: Bảng dữ liệu chuẩn hóa toàn bộ các lượt chạy.
- `benchmarks/results/report_metrics.md`: Thống kê trung vị, IQR, Success Rate, hồi quy log--log và kiểm định Mann--Whitney $U$.
- `benchmarks/results/plots/`: Các biểu đồ PNG xuất từ `analyze_and_plot.py`.

---

## 5. Cấu trúc thư mục & Tài liệu chi tiết

```text
MMAPF/
├── README.md                  # Hướng dẫn nhanh (tệp này)
├── requirements.txt           # Thư viện Python cho benchmark và thống kê
├── src/                       # Mã nguồn C++17 (tv1, tv2, tv3)
├── benchmarks/                # Bộ điều phối thực nghiệm, kiểm định độc lập và kết quả
├── data/sample/               # Bản đồ và kịch bản MovingAI (.map, .scen, .pd)
├── external/                  # Submodules bản gốc (pibt2, lacam3, EECBS)
├── report/                    # Mã nguồn LaTeX và báo cáo hoàn chỉnh (report/main.pdf)
└── docs/                      # Tài liệu kế hoạch, đặc tả metric, thiết kế benchmark
```

Tài liệu tham khảo chi tiết trong `docs/`: [PLAN.md](docs/PLAN.md), [BENCHMARK.md](docs/BENCHMARK.md), [METRICS.md](docs/METRICS.md), [EVALUATION_REPORT.md](docs/EVALUATION_REPORT.md), [PLAN_TV1.md](docs/PLAN_TV1.md), [PLAN_TV2.md](docs/PLAN_TV2.md), [PLAN_TV3.md](docs/PLAN_TV3.md), [TV3_README.md](docs/TV3_README.md).
