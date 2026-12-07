"use client";

import { useState } from "react";

interface QuizQuestion {
  id: number;
  question: string;
  options: string[];
  correctIndex: number;
  explanation: string;
}

const quizData: QuizQuestion[] = [
  {
    id: 1,
    question:
      "關於量子電腦對 Bitcoin 的威脅，以下何者正確？",
    options: [
      "Grover 演算法已經可以破解 SHA-256",
      "目前沒有任何公開演算法攻破 Bitcoin；真正的量子威脅是 Shor 對 secp256k1 ECDSA/Schnorr 的攻擊",
      "SHA-256 是 Bitcoin 最脆弱的部分",
      "量子電腦已經可以攻破 Bitcoin 挖礦",
    ],
    correctIndex: 1,
    explanation:
      "沒有任何公開演算法攻破 Bitcoin。Bitcoin 真正的量子威脅是 Shor 對 secp256k1 上 ECDSA/Schnorr 簽章的攻擊（威脅「所有權」），而非 SHA-256（Grover 只有 √ 加速，把 256-bit 削弱到約 128-bit，仍不可行）。",
  },
  {
    id: 2,
    question:
      "Grover 演算法對於無結構搜尋問題提供什麼程度的加速？",
    options: [
      "指數級加速（exponential speedup）",
      "平方根加速（√ speedup），且已被證明是最佳上限",
      "對數級加速（logarithmic speedup）",
      "沒有加速",
    ],
    correctIndex: 1,
    explanation:
      "Grover 在 N 個候選中找解需約 (π/4)√N 次 oracle 呼叫。Zalka (1999) 證明這是 oracle 模型下的最佳上限，任何量子演算法對無結構搜尋都無法超過 √ 加速。",
  },
  {
    id: 3,
    question:
      "關於 NIST 標準參數下的 LWE/Module-LWE 問題，以下何者正確？",
    options: [
      "已存在高效的量子演算法可以破解",
      "Shor 演算法可以直接解 LWE",
      "目前沒有已知的高效量子演算法能解 LWE/Module-LWE（在 NIST 標準參數下）",
      "古典電腦已經可以輕易破解",
    ],
    correctIndex: 2,
    explanation:
      "LWE 中的雜訊破壞了 Shor 依賴的隱藏週期結構。在 NIST 標準參數下，目前沒有已知的高效量子演算法能解 LWE/Module-LWE。這正是 ML-KEM 與 ML-DSA 被選為後量子標準的原因。",
  },
  {
    id: 4,
    question:
      "若 P = BQP 成立，這代表什麼意思？",
    options: [
      "量子電腦可以高效解決所有 NP 問題",
      "古典電腦能有效解量子電腦能解的問題（即量子電腦沒有本質上的多項式優勢）",
      "RSA 和 ECC 完全安全",
      "量子電腦比古典電腦慢",
    ],
    correctIndex: 1,
    explanation:
      "P = BQP 意指「量子電腦能有效解的問題，古典電腦也都能有效解」。它與 NP 無直接關係，不代表量子電腦能解 NP-complete 問題。",
  },
  {
    id: 5,
    question:
      "為什麼同一個格 (lattice) 可以有「好的 basis」和「壞的 basis」？",
    options: [
      "因為它們是不同的格",
      "因為透過 unimodular 矩陣 (det = ±1) 轉換，可以生成同一格的不同 basis；bad basis 向量長且近平行，使 CVP 難解",
      "因為格沒有唯一的定義",
      "因為電腦計算誤差",
    ],
    correctIndex: 1,
    explanation:
      "若 U 是整數矩陣且 det U = ±1（unimodular），則 B' = B·U 生成同一個 lattice。Bad basis 的向量長且幾乎平行，讓 Babai rounding 解 CVP 時容易落到錯誤的格點。格密碼的 trapdoor 思想：私鑰是 good basis（能解 CVP），公鑰是同格的 bad basis。",
  },
  {
    id: 6,
    question:
      "ML-KEM（原 CRYSTALS-Kyber）在 TLS 等協定中扮演什麼角色？",
    options: [
      "直接用來簽署訊息",
      "取代 ECDSA 憑證",
      "建立共享秘密（Key Encapsulation Mechanism），不提供身份驗證",
      "加密整個通訊內容",
    ],
    correctIndex: 2,
    explanation:
      "ML-KEM 是 Key Encapsulation Mechanism，用於建立共享秘密，之後用 KDF 導出對稱金鑰做加密。KEM 不提供身份驗證，所以 TLS 仍需要簽章（如 ML-DSA）來防中間人攻擊。",
  },
];

export default function Quiz() {
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [showResults, setShowResults] = useState<Record<number, boolean>>({});

  const handleAnswer = (questionId: number, optionIndex: number) => {
    if (showResults[questionId]) return;

    setAnswers((prev) => ({ ...prev, [questionId]: optionIndex }));
    setShowResults((prev) => ({ ...prev, [questionId]: true }));
  };

  const getScore = () => {
    let correct = 0;
    quizData.forEach((q) => {
      if (answers[q.id] === q.correctIndex) correct++;
    });
    return correct;
  };

  const allAnswered = Object.keys(answers).length === quizData.length;

  return (
    <div className="quiz-container">
      <p style={{ marginBottom: "1rem", color: "rgba(255,255,255,0.7)" }}>
        以下問題源自 pqc-study/docs/lectures/ 講義內容，測試對後量子密碼學的理解。
      </p>

      {quizData.map((q) => (
        <div key={q.id} className="quiz-question">
          <h3>
            {q.id}. {q.question}
          </h3>
          <div className="quiz-options">
            {q.options.map((option, idx) => {
              const isSelected = answers[q.id] === idx;
              const isCorrect = q.correctIndex === idx;
              const showResult = showResults[q.id];

              let className = "quiz-option";
              if (showResult && isCorrect) {
                className += " correct";
              } else if (showResult && isSelected && !isCorrect) {
                className += " incorrect";
              }

              return (
                <button
                  key={idx}
                  className={className}
                  onClick={() => handleAnswer(q.id, idx)}
                  disabled={showResults[q.id]}
                >
                  {String.fromCharCode(65 + idx)}. {option}
                </button>
              );
            })}
          </div>
          {showResults[q.id] && (
            <div className="quiz-explanation">
              {answers[q.id] === q.correctIndex ? "✓ 正確！" : "✗ 錯誤。"}
              <br />
              {q.explanation}
            </div>
          )}
        </div>
      ))}

      {allAnswered && (
        <div className="card" style={{ textAlign: "center" }}>
          <h3 style={{ color: "#00d4ff", marginBottom: "0.5rem" }}>
            測驗結果
          </h3>
          <p style={{ fontSize: "1.5rem", fontWeight: "bold" }}>
            {getScore()} / {quizData.length}
          </p>
          <p style={{ color: "rgba(255,255,255,0.7)", fontSize: "0.9rem" }}>
            詳細講義請參考{" "}
            <a
              href="https://github.com/dennislee928/QASM/tree/main/pqc-study/docs/lectures"
              target="_blank"
              rel="noopener noreferrer"
              style={{ color: "#00d4ff" }}
            >
              pqc-study/docs/lectures/
            </a>
          </p>
        </div>
      )}
    </div>
  );
}
