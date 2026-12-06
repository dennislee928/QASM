#!/usr/bin/env python3
"""
Toy Shor's Algorithm 演示
========================

此程式使用 Qiskit 實作一個教學用的 Shor 演算法，對小數字（如 15 或 21）做因式分解。

⚠️ 重要聲明：
這個演示展示的是 Shor 演算法對「整數因式分解」的攻擊機制。
這與比特幣使用的 SHA-256 完全無關！

Shor 演算法威脅的是：
- RSA 加密（基於整數因式分解）
- ECDSA / Schnorr 簽章（基於橢圓曲線離散對數）
  → 這才是比特幣面臨的量子威脅

Shor 演算法不能用來攻擊：
- SHA-256 或任何雜湊函數（Grover 只能提供平方根加速）
- 比特幣的 PoW 挖礦機制

根據 Google Quantum AI 2026-03 的估計，要威脅比特幣的 ECDSA 簽章
需要約 500,000 個物理量子位元以下的大型容錯量子電腦（此為估計值）。
目前最大的量子處理器約在 1,000-2,000 物理量子位元範圍。

來源參考：
- Google Quantum AI team research papers on quantum cryptanalysis
- NIST PQC standardization process documentation
"""

import math
from fractions import Fraction

def gcd(a: int, b: int) -> int:
    """計算最大公因數"""
    while b:
        a, b = b, a % b
    return a

def is_prime(n: int) -> bool:
    """檢查是否為質數"""
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    for i in range(3, int(math.sqrt(n)) + 1, 2):
        if n % i == 0:
            return False
    return True

def find_period_classical(a: int, N: int) -> int:
    """
    古典方式找週期 r，使得 a^r ≡ 1 (mod N)
    在真實的 Shor 演算法中，這一步是用量子電腦加速的核心部分
    """
    r = 1
    current = a % N
    while current != 1:
        current = (current * a) % N
        r += 1
        if r > N:  # 安全檢查
            return -1
    return r

def classical_shor_simulation(N: int, verbose: bool = True) -> tuple:
    """
    模擬 Shor 演算法的古典部分
    實際的量子版本會用 QPE 來找週期
    """
    if verbose:
        print(f"\n{'='*60}")
        print(f"Shor 演算法模擬：因式分解 N = {N}")
        print('='*60)

    # 步驟 1：檢查是否為偶數
    if N % 2 == 0:
        if verbose:
            print(f"  N 是偶數，直接分解：{N} = 2 × {N // 2}")
        return (2, N // 2)

    # 步驟 2：檢查是否為某數的冪次
    for b in range(2, int(math.log2(N)) + 1):
        a = int(round(N ** (1 / b)))
        if a ** b == N:
            if verbose:
                print(f"  N 是 {a}^{b}，直接分解")
            return (a, N // a)

    # 步驟 3：選擇隨機的 a（這裡我們遍歷嘗試）
    if verbose:
        print("\n  嘗試不同的 a 值來找週期...")

    for a in range(2, N):
        g = gcd(a, N)
        if g > 1:
            # 運氣好，直接找到因子
            if verbose:
                print(f"  a = {a}: gcd({a}, {N}) = {g} → 直接找到因子！")
            return (g, N // g)

        # 步驟 4：找週期 r 使得 a^r ≡ 1 (mod N)
        # 這一步在真正的量子電腦上使用 QPE 加速
        r = find_period_classical(a, N)

        if verbose:
            print(f"  a = {a}: 週期 r = {r}", end="")

        if r == -1 or r % 2 != 0:
            if verbose:
                print(" → 週期為奇數或無效，跳過")
            continue

        # 步驟 5：檢查 a^(r/2) ≢ -1 (mod N)
        x = pow(a, r // 2, N)
        if x == N - 1:
            if verbose:
                print(f" → a^(r/2) ≡ -1 (mod N)，跳過")
            continue

        # 步驟 6：計算因子
        factor1 = gcd(x - 1, N)
        factor2 = gcd(x + 1, N)

        if verbose:
            print(f" → a^(r/2) = {x}")
            print(f"  計算：gcd({x}-1, {N}) = {factor1}")
            print(f"  計算：gcd({x}+1, {N}) = {factor2}")

        if factor1 > 1 and factor1 < N:
            if verbose:
                print(f"\n  ✓ 成功！{N} = {factor1} × {N // factor1}")
            return (factor1, N // factor1)
        if factor2 > 1 and factor2 < N:
            if verbose:
                print(f"\n  ✓ 成功！{N} = {factor2} × {N // factor2}")
            return (factor2, N // factor2)

        if verbose:
            print(" → 未找到有效因子，繼續嘗試")

    return None

def quantum_simulation_with_qiskit(N: int) -> None:
    """
    使用 Qiskit 的量子電路模擬
    注意：這只是教學演示，真正的 Shor 電路需要更多量子位元
    """
    print(f"\n{'='*60}")
    print(f"Qiskit 量子電路模擬（教學簡化版）")
    print('='*60)

    try:
        from qiskit import QuantumCircuit
        from qiskit_aer import AerSimulator
        from qiskit.visualization import circuit_drawer
    except ImportError:
        print("  ⚠️ Qiskit 未安裝或版本不相容")
        print("  安裝方式：pip install qiskit qiskit-aer")
        return

    # 為教學目的，我們建立一個簡化的量子相位估計電路
    # 真正的 Shor 電路需要指數多的量子位元
    n_qubits = 4  # 簡化演示

    qc = QuantumCircuit(n_qubits, n_qubits)
    qc.h(range(n_qubits))  # Hadamard gates 建立疊加態
    qc.barrier()

    # 模擬 controlled modular exponentiation
    for i in range(n_qubits - 1):
        qc.cx(i, i + 1)

    qc.barrier()

    # Inverse QFT (簡化版)
    for i in range(n_qubits // 2):
        qc.swap(i, n_qubits - i - 1)
    for i in range(n_qubits):
        qc.h(i)

    qc.measure(range(n_qubits), range(n_qubits))

    print("\n  量子電路（簡化版本，僅供概念演示）：")
    print(qc.draw(output='text'))

    # 執行模擬
    simulator = AerSimulator()
    job = simulator.run(qc, shots=1000)
    result = job.result()
    counts = result.get_counts()

    print("\n  測量結果分布：")
    sorted_counts = sorted(counts.items(), key=lambda x: -x[1])
    for state, count in sorted_counts[:5]:
        print(f"    |{state}⟩: {count} 次 ({count/10:.1f}%)")

    print("\n  💡 說明：")
    print("     真正的 Shor 電路會從測量結果中提取週期")
    print("     然後用古典後處理找出因子")
    print("     這裡的電路是極度簡化的概念演示")

def main():
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║          Toy Shor's Algorithm 演示                           ║")
    print("║   展示量子電腦如何威脅整數因式分解（不是 SHA-256！）           ║")
    print("╚══════════════════════════════════════════════════════════════╝")

    # 測試幾個小數字
    test_numbers = [15, 21, 35, 77, 91]

    print("\n【古典模擬 Shor 演算法的核心邏輯】")
    for N in test_numbers:
        result = classical_shor_simulation(N, verbose=True)
        if result:
            p, q = result
            assert p * q == N, f"驗證失敗：{p} × {q} ≠ {N}"
            print(f"  驗證：{p} × {q} = {p * q} ✓")

    # Qiskit 模擬
    quantum_simulation_with_qiskit(15)

    # 重要聲明
    print("\n" + "="*60)
    print("⚠️  重要：這與比特幣的 SHA-256 完全無關！")
    print("="*60)
    print("""
    Shor 演算法威脅的是：
    ├─ RSA 加密（整數因式分解）
    └─ ECDSA / Schnorr（橢圓曲線離散對數）
       → 這是比特幣簽章使用的，確實有長期量子威脅

    Shor 演算法不能攻擊：
    ├─ SHA-256 或任何雜湊函數
    └─ 比特幣的 PoW 挖礦

    實務考量：
    ├─ 破解 secp256k1 ECDSA 需要約 500,000 個物理量子位元以下
    │  （根據 Google Quantum AI 2026-03 估計）
    ├─ 目前最大的量子處理器約 1,000-2,000 物理量子位元
    └─ 距離威脅比特幣還有很長的路

    結論：比特幣目前安全，但應開始準備 post-quantum 遷移
    """)

if __name__ == "__main__":
    main()
