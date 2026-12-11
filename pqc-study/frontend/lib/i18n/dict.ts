// UI strings. zh-TW is the reference language; `en` must have exactly the same keys
// (enforced by the `Record<Key, string>` type below). Placeholders use {name}.

const zh = {
  "meta.title": "QASM — PQC 教學實驗室",
  "lang.switch": "Language",
  "intro":
    "這是一個後量子密碼學 (Post-Quantum Cryptography, PQC) 的教學示範平台。你可以調整格 (lattice) 的 basis 與 LWE 的參數，即時看到結果，以及每個數字代表什麼意義。",
  "banner": "⚠️ 教學示範，非正式加密實作（Educational demo, not production crypto）",
  "galacticLink": "銀河級格演算法能破解比特幣嗎？— 量子硬體結果儀表板",
  "loading3d": "載入 3D 場景...",
  "loadingFixtures": "載入格資料...",

  // Lattice section
  "lat.h2": "互動式格視覺化 (Lattice Visualization)",
  "lat.dim.label": "維度",
  "lat.dim.2": "2D（n = 2）",
  "lat.dim.3": "3D（n = 3）",
  "lat.dim.hint3": "3D 模式：拖曳旋轉、滾輪縮放、右鍵平移。格點顏色越飽和代表 z 越高；半透明斜方體是 fundamental parallelepiped，體積 = |det B|。",
  "lat.mode.good": "Good Basis（短、近正交）",
  "lat.mode.bad": "Bad Basis（長、近平行）",
  "lat.mode.custom": "自訂 Basis",
  "lat.custom.hint":
    "輸入整數 basis 向量（每列一個 b_i）。也可以用 unimodular 矩陣 U (det = ±1) 把 good basis 變成同一格的另一組 basis。",
  "lat.custom.U": "U（{n}×{n} 整數）",
  "lat.custom.applyU": "套用 B' = U·B_good",
  "lat.custom.Ubad": "U 的 det = {d}，不是 ±1，因此 U·B 會生成不同（更稀疏）的格。",
  "lat.custom.degenerate": "basis 向量線性相依（det = 0），無法生成滿維度的格。",
  "lat.legend.vec": "Basis 向量 b{i}",
  "lat.legend.points": "格點 (Lattice Points)",
  "lat.legend.para": "Fundamental Parallelepiped",
  "lat.caption":
    "n = 2、3 為 toy 示意，實際安全性來自高維（數百維），非真實參數。",

  "stats.h3": "目前 Basis 的數值與意義",
  "stats.len": "向量長度 |b1|, |b2|",
  "stats.len.why": "越短越好：短向量讓「四捨五入」到格點的誤差小。",
  "stats.angle": "夾角",
  "stats.angle.why": "每對向量的夾角越接近 90° 越好；接近 0° 或 180° 代表兩向量幾乎平行。",
  "stats.det": "|det B|（平行四邊形面積）",
  "stats.det3": "|det B|（平行六面體體積）",
  "stats.det.why": "同一個格的所有 basis，|det| 一定相同；它是格的「密度」。",
  "stats.hr": "Hadamard ratio",
  "stats.hr.why": "1 = 完全正交（最好）；接近 0 = 近乎平行（最差）。",
  "stats.same": "與 good basis 同一個格？",
  "stats.same.yes": "是：B = U·B_good，U 為整數且 det = ±1。",
  "stats.same.no": "否：這組 basis 生成的是另一個格。",
  "stats.babai.h4": "Babai rounding 實驗：用目前 basis 解 CVP",
  "stats.babai.desc":
    "隨機取 {trials} 個目標點 t，用 Babai rounding（把 t 的座標四捨五入）找最近格點，再和暴力搜尋得到的真正最近點比較。",
  "stats.babai.good": "Good basis 命中率",
  "stats.babai.current": "目前 basis 命中率",
  "stats.babai.example": "範例 t = {t}：正確最近點 {c}，Babai 給出 {g}（good）/ {b}（目前），距離 {dg} / {db}。",
  "stats.babai.verdict.good":
    "解讀：目前 basis 的命中率和 good basis 差不多，表示它夠「好」，四捨五入就能解 CVP。",
  "stats.babai.verdict.bad":
    "解讀：命中率明顯下降。格點完全一樣，但 basis 長且近平行，四捨五入的誤差被放大，常落到錯誤格點。這就是格密碼的 trapdoor：私鑰 = good basis，公鑰 = bad basis。",
  "stats.babai.verdict.other":
    "解讀：命中率偏低，表示這組 basis 長或近平行，四捨五入常找錯格點。可用 LLL 等 basis reduction 找回較好的 basis。",
  "stats.rerun": "換一批目標點",

  "why.h3": "為什麼兩組 Basis 生成同一個格？",
  "why.p1":
    "Good basis g1=(2,1), g2=(−1,3) 與 Bad basis b1=(7,14), b2=(4,9) 之間差一個 unimodular 矩陣 U=[[5,3],[3,2]]（det = 1）：B_bad = U·B_good。",
  "why.p2":
    "兩者 |det| = 7 相同（fundamental parallelepiped 面積不變），但 bad basis 向量更長、更接近平行，使得 Babai rounding 解 CVP 時容易落到錯誤的格點。",
  "why.p1_3":
    "3D 版本：good basis g1=(2,1,0), g2=(−1,2,1), g3=(0,−1,2) 乘上 U=[[3,2,2],[2,1,1],[2,1,2]]（det = −1）得到 bad basis b1=(4,5,6), b2=(3,3,3), b3=(3,2,5)：B_bad = U·B_good。",
  "why.p2_3":
    "兩者 |det| = 12 相同（斜方體體積不變），但 bad basis 的 Hadamard ratio 從 0.99 掉到約 0.35，斜方體被壓得又長又扁。維度越高，這種「壞 basis」越難還原：真實格密碼用數百維，LLL/BKZ 等 basis reduction 也無法有效找回短向量。",

  // LWE section
  "lwe.h2": "LWE 互動實驗 (Learning With Errors)",
  "lwe.intro":
    "LWE 公鑰是 b = A·s + e (mod q)，其中 s 是秘密、e 是小雜訊。加密 1 個 bit：隨機挑選一部分樣本相加，bit = 1 時再加上 ⌊q/2⌋。解密時算 w = v − u·s，看 w 比較靠近 0 還是 q/2。調整下面的參數，觀察雜訊如何影響正確性。",
  "lwe.secretWarn": "教學用途：這裡會直接顯示秘密 s 與雜訊 e，真實系統絕不會公開。",
  "lwe.presets": "預設組合",
  "lwe.preset.default": "教學預設 (n=4, q=97, E=2)",
  "lwe.preset.noisy": "雜訊太大",
  "lwe.preset.noNoise": "零雜訊（不安全）",
  "lwe.preset.kyberQ": "q = 3329（ML-KEM 的模數，toy n）",
  "lwe.n": "n：秘密維度",
  "lwe.n.help": "s 與 A 每列的長度。越大越難攻擊（ML-KEM 用 256·k）。",
  "lwe.q": "q：模數",
  "lwe.q.help": "所有運算 mod q。q 越大，雜訊空間越寬裕。",
  "lwe.E": "E：雜訊上限",
  "lwe.E.help": "每個 e_i 在 [−E, E] 之間。雜訊是安全性的來源，也是解密錯誤的來源。",
  "lwe.m": "m：公鑰樣本數",
  "lwe.m.help": "A 的列數。加密時大約挑一半相加，雜訊也跟著累加。",
  "lwe.bit": "明文 bit",
  "lwe.seed": "亂數種子",
  "lwe.seed.random": "隨機種子",
  "lwe.warn.bound":
    "注意：最壞情況 m·E = {wc} > ⌊q/4⌋ = {th}，不保證每次都能正確解密（不是錯誤，可以實驗看看）。",
  "lwe.ok.bound": "最壞情況 m·E = {wc} ≤ ⌊q/4⌋ = {th}：保證一定能正確解密。",

  "lwe.keys.h3": "1. 金鑰產生",
  "lwe.keys.s": "秘密 s",
  "lwe.keys.table": "公鑰 (A, b)，b_i = A_i·s + e_i mod q",
  "lwe.col.i": "i",
  "lwe.col.A": "A_i",
  "lwe.col.e": "e_i（秘密）",
  "lwe.col.b": "b_i",
  "lwe.col.sel": "選中?",
  "lwe.enc.h3": "2. 加密",
  "lwe.enc.desc":
    "挑選子集 S（表中標 ✓ 的列），u = Σ A_i，v = Σ b_i + bit·⌊q/2⌋ (mod q)。",
  "lwe.dec.h3": "3. 解密",
  "lwe.result.correct": "✓ 解密正確：得到 {d}，原文是 {bit}",
  "lwe.result.wrong": "✗ 解密錯誤：得到 {d}，原文是 {bit}",

  "lwe.ring.title": "Z_q 圓環：w 落在哪一區？",
  "lwe.ring.zero": "解成 0 的區域",
  "lwe.ring.one": "解成 1 的區域",
  "lwe.ring.ideal": "理想位置 bit·⌊q/2⌋",
  "lwe.ring.w": "實際 w",

  "lwe.explain.h3": "結果解讀",
  "lwe.explain.step1":
    "w = v − u·s = {v} − {us} ≡ {w} (mod q)。展開後 w = bit·⌊q/2⌋ + Σ_{i∈S} e_i，因為 A·s 的部分被 u·s 抵消了。",
  "lwe.explain.step2":
    "所以 w 和理想位置 {ideal} 的差，就是累積雜訊 Σe = {ns}（共 {k} 個樣本相加）。",
  "lwe.explain.ok":
    "|Σe| = {abs} ≤ ⌊q/4⌋ = {th}，w 仍落在正確的半圓，所以解密正確。",
  "lwe.explain.fail":
    "|Σe| = {abs} > ⌊q/4⌋ = {th}，雜訊把 w 推過了決策邊界，所以解密錯誤。想修正：降低 E 或 m，或提高 q。",
  "lwe.explain.noNoise":
    "E = 0 時 b = A·s 沒有雜訊，只要 n 筆樣本就能用高斯消去法解出 s：解密永遠正確，但完全不安全。雜訊正是 LWE 難解的原因。",
  "lwe.explain.security":
    "安全性直覺：攻擊者只看到 (A, b)。n = {n} 時只有 q^n ≈ {space} 種可能的 s，暴力搜尋即可破解；ML-KEM 用 n = 256·k、q = 3329，搜尋空間遠超任何電腦能力。",

  "lwe.mc.h3": "4. 錯誤率實驗 (Monte Carlo)",
  "lwe.mc.desc": "用目前參數、隨機 bit 與隨機種子重複加解密，統計解密錯誤的比例。",
  "lwe.mc.run": "跑 {n} 次",
  "lwe.mc.result": "{f} / {t} 次解密錯誤（錯誤率 {p}%）",
  "lwe.mc.zero": "0 次錯誤：在這組參數下，雜訊預算很充足。",
  "lwe.mc.some":
    "有錯誤：雜訊累積偶爾超過 ⌊q/4⌋。真實方案會選參數讓錯誤率低到約 2⁻¹³⁸ 以下。",

  // Quiz
  "quiz.h2": "PQC 知識測驗",
  "quiz.intro": "以下問題源自 pqc-study/docs/lectures/ 講義內容，測試對後量子密碼學的理解。",
  "quiz.correct": "✓ 正確！",
  "quiz.wrong": "✗ 錯誤。",
  "quiz.result": "測驗結果",
  "quiz.more": "詳細講義請參考",
  "quiz.reset": "重新作答",

  "footer.source": "原始碼：",
  "footer.data":
    "資料來源：pqc-study/docs/lectures/ 講義（經 fact-check 修正後版本）、pqc-study/frontend-fixtures/；LWE 實驗為 pqc-study/01-lattice-lwe-lab 的 TypeScript 移植。",
} as const;

export type Key = keyof typeof zh;

const en: Record<Key, string> = {
  "meta.title": "QASM — PQC Teaching Lab",
  "lang.switch": "語言",
  "intro":
    "A teaching platform for post-quantum cryptography (PQC). Change the lattice basis and the LWE parameters, see the result right away, and read what each number means.",
  "banner": "⚠️ Educational demo, not production crypto",
  "galacticLink": "Can the Galactic lattice algorithm crack Bitcoin? — hardware results dashboard",
  "loading3d": "Loading 3D scene...",
  "loadingFixtures": "Loading lattice data...",

  "lat.h2": "Interactive Lattice Visualization",
  "lat.dim.label": "Dimension",
  "lat.dim.2": "2D (n = 2)",
  "lat.dim.3": "3D (n = 3)",
  "lat.dim.hint3": "3D mode: drag to rotate, scroll to zoom, right-drag to pan. More saturated points are higher in z; the translucent box is the fundamental parallelepiped, whose volume = |det B|.",
  "lat.mode.good": "Good basis (short, near-orthogonal)",
  "lat.mode.bad": "Bad basis (long, near-parallel)",
  "lat.mode.custom": "Custom basis",
  "lat.custom.hint":
    "Enter integer basis vectors (one b_i per row). Or use a unimodular matrix U (det = ±1) to turn the good basis into another basis of the same lattice.",
  "lat.custom.U": "U ({n}×{n} integers)",
  "lat.custom.applyU": "Apply B' = U·B_good",
  "lat.custom.Ubad": "det U = {d}, not ±1, so U·B generates a different (sparser) lattice.",
  "lat.custom.degenerate": "The basis vectors are linearly dependent (det = 0) and cannot span a full-rank lattice.",
  "lat.legend.vec": "Basis vector b{i}",
  "lat.legend.points": "Lattice points",
  "lat.legend.para": "Fundamental parallelepiped",
  "lat.caption":
    "n = 2 and 3 are toy illustrations. Real security comes from high dimensions (hundreds); these are not real parameters.",

  "stats.h3": "Numbers for the current basis, and what they mean",
  "stats.len": "Vector lengths |b1|, |b2|",
  "stats.len.why": "Shorter is better: short vectors keep the rounding error small.",
  "stats.angle": "Angle",
  "stats.angle.why": "For each pair, closer to 90° is better. Near 0° or 180° means the two vectors are almost parallel.",
  "stats.det": "|det B| (parallelogram area)",
  "stats.det3": "|det B| (parallelepiped volume)",
  "stats.det.why": "Every basis of the same lattice has the same |det|. It measures the lattice's density.",
  "stats.hr": "Hadamard ratio",
  "stats.hr.why": "1 = perfectly orthogonal (best). Near 0 = nearly parallel (worst).",
  "stats.same": "Same lattice as the good basis?",
  "stats.same.yes": "Yes: B = U·B_good with U an integer matrix and det = ±1.",
  "stats.same.no": "No: this basis generates a different lattice.",
  "stats.babai.h4": "Babai rounding test: solve CVP with the current basis",
  "stats.babai.desc":
    "Pick {trials} random targets t. Babai rounding rounds t's coordinates to find a nearby lattice point; we compare it with the true closest point from brute-force search.",
  "stats.babai.good": "Good-basis hit rate",
  "stats.babai.current": "Current-basis hit rate",
  "stats.babai.example": "Example t = {t}: true closest {c}, Babai gives {g} (good) / {b} (current), distance {dg} / {db}.",
  "stats.babai.verdict.good":
    "Reading: the current basis does about as well as the good basis, so it is \"good\" enough for rounding to solve CVP.",
  "stats.babai.verdict.bad":
    "Reading: the hit rate drops sharply. The lattice points are identical, but the basis is long and nearly parallel, so rounding errors are amplified and often land on the wrong point. This is the lattice trapdoor: private key = good basis, public key = bad basis.",
  "stats.babai.verdict.other":
    "Reading: the hit rate is low, which means this basis is long or nearly parallel, so rounding often picks the wrong point. Basis reduction (e.g. LLL) can recover a better basis.",
  "stats.rerun": "New targets",

  "why.h3": "Why do the two bases generate the same lattice?",
  "why.p1":
    "The good basis g1=(2,1), g2=(−1,3) and the bad basis b1=(7,14), b2=(4,9) differ by the unimodular matrix U=[[5,3],[3,2]] (det = 1): B_bad = U·B_good.",
  "why.p2":
    "Both have |det| = 7 (the fundamental parallelepiped keeps the same area), but the bad basis vectors are longer and closer to parallel, so Babai rounding often lands on the wrong lattice point when solving CVP.",
  "why.p1_3":
    "3D version: the good basis g1=(2,1,0), g2=(−1,2,1), g3=(0,−1,2) times U=[[3,2,2],[2,1,1],[2,1,2]] (det = −1) gives the bad basis b1=(4,5,6), b2=(3,3,3), b3=(3,2,5): B_bad = U·B_good.",
  "why.p2_3":
    "Both have |det| = 12 (the box keeps the same volume), but the Hadamard ratio falls from 0.99 to about 0.35, squashing the box long and flat. The higher the dimension, the harder a bad basis is to undo: real lattice crypto uses hundreds of dimensions, where basis reduction such as LLL/BKZ cannot efficiently recover short vectors.",

  "lwe.h2": "Interactive LWE Lab (Learning With Errors)",
  "lwe.intro":
    "The LWE public key is b = A·s + e (mod q), where s is the secret and e is small noise. To encrypt one bit, add up a random subset of samples, plus ⌊q/2⌋ if the bit is 1. To decrypt, compute w = v − u·s and check whether w is closer to 0 or to q/2. Change the parameters below to see how noise affects correctness.",
  "lwe.secretWarn": "Teaching only: the secret s and noise e are shown here. A real system never reveals them.",
  "lwe.presets": "Presets",
  "lwe.preset.default": "Teaching default (n=4, q=97, E=2)",
  "lwe.preset.noisy": "Too much noise",
  "lwe.preset.noNoise": "No noise (insecure)",
  "lwe.preset.kyberQ": "q = 3329 (ML-KEM modulus, toy n)",
  "lwe.n": "n: secret dimension",
  "lwe.n.help": "Length of s and of each row of A. Bigger is harder to attack (ML-KEM uses 256·k).",
  "lwe.q": "q: modulus",
  "lwe.q.help": "All arithmetic is mod q. A larger q leaves more room for noise.",
  "lwe.E": "E: noise bound",
  "lwe.E.help": "Each e_i is in [−E, E]. Noise is the source of security and also the source of decryption errors.",
  "lwe.m": "m: public samples",
  "lwe.m.help": "Rows of A. Encryption adds roughly half of them, and their noise adds up too.",
  "lwe.bit": "Plaintext bit",
  "lwe.seed": "Random seed",
  "lwe.seed.random": "Random seed",
  "lwe.warn.bound":
    "Note: worst case m·E = {wc} > ⌊q/4⌋ = {th}, so correct decryption is not guaranteed (this isn't an error; try it and see).",
  "lwe.ok.bound": "Worst case m·E = {wc} ≤ ⌊q/4⌋ = {th}: decryption is guaranteed to be correct.",

  "lwe.keys.h3": "1. Key generation",
  "lwe.keys.s": "Secret s",
  "lwe.keys.table": "Public key (A, b), b_i = A_i·s + e_i mod q",
  "lwe.col.i": "i",
  "lwe.col.A": "A_i",
  "lwe.col.e": "e_i (secret)",
  "lwe.col.b": "b_i",
  "lwe.col.sel": "Picked?",
  "lwe.enc.h3": "2. Encryption",
  "lwe.enc.desc":
    "Pick a subset S (rows marked ✓): u = Σ A_i, v = Σ b_i + bit·⌊q/2⌋ (mod q).",
  "lwe.dec.h3": "3. Decryption",
  "lwe.result.correct": "✓ Decrypted correctly: got {d}, plaintext was {bit}",
  "lwe.result.wrong": "✗ Decryption failed: got {d}, plaintext was {bit}",

  "lwe.ring.title": "The Z_q ring: which region does w land in?",
  "lwe.ring.zero": "Decodes to 0",
  "lwe.ring.one": "Decodes to 1",
  "lwe.ring.ideal": "Ideal position bit·⌊q/2⌋",
  "lwe.ring.w": "Actual w",

  "lwe.explain.h3": "What the result means",
  "lwe.explain.step1":
    "w = v − u·s = {v} − {us} ≡ {w} (mod q). Expanded, w = bit·⌊q/2⌋ + Σ_{i∈S} e_i, because the A·s part cancels against u·s.",
  "lwe.explain.step2":
    "So the gap between w and the ideal position {ideal} is exactly the accumulated noise Σe = {ns} (from {k} summed samples).",
  "lwe.explain.ok":
    "|Σe| = {abs} ≤ ⌊q/4⌋ = {th}, so w stays in the correct half of the ring and decryption is correct.",
  "lwe.explain.fail":
    "|Σe| = {abs} > ⌊q/4⌋ = {th}: the noise pushed w across the decision boundary, so decryption failed. To fix it, lower E or m, or raise q.",
  "lwe.explain.noNoise":
    "With E = 0, b = A·s has no noise, so n samples are enough to recover s by Gaussian elimination. Decryption always works, but the scheme is completely insecure. Noise is what makes LWE hard.",
  "lwe.explain.security":
    "Security intuition: an attacker sees only (A, b). With n = {n} there are only q^n ≈ {space} possible secrets, so brute force breaks it. ML-KEM uses n = 256·k and q = 3329, a search space far beyond any computer.",

  "lwe.mc.h3": "4. Failure-rate experiment (Monte Carlo)",
  "lwe.mc.desc": "Encrypt and decrypt many times with the current parameters, a random bit and a random seed, and count the failures.",
  "lwe.mc.run": "Run {n} trials",
  "lwe.mc.result": "{f} / {t} decryptions failed (failure rate {p}%)",
  "lwe.mc.zero": "No failures: these parameters leave plenty of noise budget.",
  "lwe.mc.some":
    "Some failures: the accumulated noise sometimes exceeds ⌊q/4⌋. Real schemes pick parameters so the failure rate is below about 2⁻¹³⁸.",

  "quiz.h2": "PQC Quiz",
  "quiz.intro": "These questions come from the pqc-study/docs/lectures/ notes and test your understanding of post-quantum cryptography.",
  "quiz.correct": "✓ Correct!",
  "quiz.wrong": "✗ Incorrect.",
  "quiz.result": "Your score",
  "quiz.more": "Full lecture notes:",
  "quiz.reset": "Try again",

  "footer.source": "Source code: ",
  "footer.data":
    "Data sources: pqc-study/docs/lectures/ notes (fact-checked version) and pqc-study/frontend-fixtures/. The LWE lab is a TypeScript port of pqc-study/01-lattice-lwe-lab.",
};

export type Lang = "zh-TW" | "en";
export const LANGS: Lang[] = ["zh-TW", "en"];
export const dicts: Record<Lang, Record<Key, string>> = { "zh-TW": zh, en };
