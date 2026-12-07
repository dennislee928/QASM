"use client";

import { useState } from "react";
import { useI18n } from "@/lib/i18n/I18nProvider";

type L<T> = { zh: T; en: T };

interface QuizQuestion {
  id: number;
  question: L<string>;
  options: L<string[]>;
  correctIndex: number;
  explanation: L<string>;
}

const quizData: QuizQuestion[] = [
  {
    id: 1,
    question: {
      zh: "關於量子電腦對 Bitcoin 的威脅，以下何者正確？",
      en: "Which statement about the quantum threat to Bitcoin is correct?",
    },
    options: {
      zh: [
        "Grover 演算法已經可以破解 SHA-256",
        "目前沒有任何公開演算法攻破 Bitcoin；真正的量子威脅是 Shor 對 secp256k1 ECDSA/Schnorr 的攻擊",
        "SHA-256 是 Bitcoin 最脆弱的部分",
        "量子電腦已經可以攻破 Bitcoin 挖礦",
      ],
      en: [
        "Grover's algorithm can already break SHA-256",
        "No public algorithm breaks Bitcoin today; the real quantum threat is Shor's attack on secp256k1 ECDSA/Schnorr",
        "SHA-256 is the weakest part of Bitcoin",
        "Quantum computers can already break Bitcoin mining",
      ],
    },
    correctIndex: 1,
    explanation: {
      zh: "沒有任何公開演算法攻破 Bitcoin。Bitcoin 真正的量子威脅是 Shor 對 secp256k1 上 ECDSA/Schnorr 簽章的攻擊（威脅「所有權」），而非 SHA-256（Grover 只有 √ 加速，把 256-bit 削弱到約 128-bit，仍不可行）。",
      en: "No public algorithm breaks Bitcoin. Its real quantum threat is Shor's attack on ECDSA/Schnorr signatures over secp256k1 (a threat to ownership), not SHA-256: Grover gives only a √ speedup, reducing 256-bit security to about 128-bit, which is still infeasible.",
    },
  },
  {
    id: 2,
    question: {
      zh: "Grover 演算法對於無結構搜尋問題提供什麼程度的加速？",
      en: "How much speedup does Grover's algorithm give for unstructured search?",
    },
    options: {
      zh: [
        "指數級加速（exponential speedup）",
        "平方根加速（√ speedup），且已被證明是最佳上限",
        "對數級加速（logarithmic speedup）",
        "沒有加速",
      ],
      en: [
        "Exponential speedup",
        "Square-root (√) speedup, and this is proven optimal",
        "Logarithmic speedup",
        "No speedup",
      ],
    },
    correctIndex: 1,
    explanation: {
      zh: "Grover 在 N 個候選中找解需約 (π/4)√N 次 oracle 呼叫。Zalka (1999) 證明這是 oracle 模型下的最佳上限，任何量子演算法對無結構搜尋都無法超過 √ 加速。",
      en: "Grover needs about (π/4)√N oracle calls to search N candidates. Zalka (1999) proved this is optimal in the oracle model: no quantum algorithm beats a √ speedup for unstructured search.",
    },
  },
  {
    id: 3,
    question: {
      zh: "關於 NIST 標準參數下的 LWE/Module-LWE 問題，以下何者正確？",
      en: "Which is correct about LWE/Module-LWE at NIST standard parameters?",
    },
    options: {
      zh: [
        "已存在高效的量子演算法可以破解",
        "Shor 演算法可以直接解 LWE",
        "目前沒有已知的高效量子演算法能解 LWE/Module-LWE（在 NIST 標準參數下）",
        "古典電腦已經可以輕易破解",
      ],
      en: [
        "An efficient quantum algorithm already breaks it",
        "Shor's algorithm solves LWE directly",
        "No efficient quantum algorithm is known for LWE/Module-LWE at NIST standard parameters",
        "Classical computers already break it easily",
      ],
    },
    correctIndex: 2,
    explanation: {
      zh: "LWE 中的雜訊破壞了 Shor 依賴的隱藏週期結構。在 NIST 標準參數下，目前沒有已知的高效量子演算法能解 LWE/Module-LWE。這正是 ML-KEM 與 ML-DSA 被選為後量子標準的原因。",
      en: "The noise in LWE destroys the hidden periodic structure Shor relies on. At NIST standard parameters no efficient quantum algorithm is known for LWE/Module-LWE, which is why ML-KEM and ML-DSA were chosen as post-quantum standards.",
    },
  },
  {
    id: 4,
    question: {
      zh: "若 P = BQP 成立，這代表什麼意思？",
      en: "If P = BQP, what would that mean?",
    },
    options: {
      zh: [
        "量子電腦可以高效解決所有 NP 問題",
        "古典電腦能有效解量子電腦能解的問題（即量子電腦沒有本質上的多項式優勢）",
        "RSA 和 ECC 完全安全",
        "量子電腦比古典電腦慢",
      ],
      en: [
        "Quantum computers can efficiently solve every NP problem",
        "Classical computers can efficiently solve whatever quantum computers can (no inherent polynomial quantum advantage)",
        "RSA and ECC are completely secure",
        "Quantum computers are slower than classical ones",
      ],
    },
    correctIndex: 1,
    explanation: {
      zh: "P = BQP 意指「量子電腦能有效解的問題，古典電腦也都能有效解」。它與 NP 無直接關係，不代表量子電腦能解 NP-complete 問題。",
      en: "P = BQP means every problem a quantum computer solves efficiently can also be solved efficiently classically. It says nothing directly about NP and does not mean quantum computers solve NP-complete problems.",
    },
  },
  {
    id: 5,
    question: {
      zh: "為什麼同一個格 (lattice) 可以有「好的 basis」和「壞的 basis」？",
      en: "Why can the same lattice have a \"good\" basis and a \"bad\" basis?",
    },
    options: {
      zh: [
        "因為它們是不同的格",
        "因為透過 unimodular 矩陣 (det = ±1) 轉換，可以生成同一格的不同 basis；bad basis 向量長且近平行，使 CVP 難解",
        "因為格沒有唯一的定義",
        "因為電腦計算誤差",
      ],
      en: [
        "Because they are different lattices",
        "A unimodular matrix (det = ±1) turns one basis into another for the same lattice; a bad basis has long, nearly parallel vectors that make CVP hard",
        "Because a lattice has no unique definition",
        "Because of floating-point error",
      ],
    },
    correctIndex: 1,
    explanation: {
      zh: "若 U 是整數矩陣且 det U = ±1（unimodular），則 B' = U·B 生成同一個 lattice。Bad basis 的向量長且幾乎平行，讓 Babai rounding 解 CVP 時容易落到錯誤的格點。格密碼的 trapdoor 思想：私鑰是 good basis（能解 CVP），公鑰是同格的 bad basis。",
      en: "If U is an integer matrix with det U = ±1 (unimodular), then B' = U·B generates the same lattice. A bad basis has long, nearly parallel vectors, so Babai rounding often lands on the wrong point when solving CVP. That's the lattice trapdoor: the private key is a good basis (which can solve CVP), the public key a bad basis of the same lattice.",
    },
  },
  {
    id: 6,
    question: {
      zh: "ML-KEM（原 CRYSTALS-Kyber）在 TLS 等協定中扮演什麼角色？",
      en: "What role does ML-KEM (formerly CRYSTALS-Kyber) play in protocols such as TLS?",
    },
    options: {
      zh: [
        "直接用來簽署訊息",
        "取代 ECDSA 憑證",
        "建立共享秘密（Key Encapsulation Mechanism），不提供身份驗證",
        "加密整個通訊內容",
      ],
      en: [
        "Signing messages directly",
        "Replacing ECDSA certificates",
        "Establishing a shared secret (Key Encapsulation Mechanism), with no authentication",
        "Encrypting the whole connection",
      ],
    },
    correctIndex: 2,
    explanation: {
      zh: "ML-KEM 是 Key Encapsulation Mechanism，用於建立共享秘密，之後用 KDF 導出對稱金鑰做加密。KEM 不提供身份驗證，所以 TLS 仍需要簽章（如 ML-DSA）來防中間人攻擊。",
      en: "ML-KEM is a Key Encapsulation Mechanism: it establishes a shared secret, from which a KDF derives symmetric keys for encryption. A KEM does not authenticate anyone, so TLS still needs signatures (such as ML-DSA) to stop man-in-the-middle attacks.",
    },
  },
];

export default function Quiz() {
  const { t, pick } = useI18n();
  const [answers, setAnswers] = useState<Record<number, number>>({});

  const handleAnswer = (questionId: number, optionIndex: number) => {
    if (questionId in answers) return;
    setAnswers((prev) => ({ ...prev, [questionId]: optionIndex }));
  };

  const score = quizData.filter((q) => answers[q.id] === q.correctIndex).length;
  const allAnswered = Object.keys(answers).length === quizData.length;

  return (
    <div className="quiz-container">
      <p style={{ marginBottom: "1rem", color: "rgba(255,255,255,0.7)" }}>{t("quiz.intro")}</p>

      {quizData.map((q) => {
        const answered = q.id in answers;
        return (
          <div key={q.id} className="quiz-question">
            <h3>
              {q.id}. {pick(q.question)}
            </h3>
            <div className="quiz-options">
              {pick(q.options).map((option, idx) => {
                const isSelected = answers[q.id] === idx;
                const isCorrect = q.correctIndex === idx;
                let className = "quiz-option";
                if (answered && isCorrect) className += " correct";
                else if (answered && isSelected) className += " incorrect";
                return (
                  <button
                    key={idx}
                    className={className}
                    onClick={() => handleAnswer(q.id, idx)}
                    disabled={answered}
                  >
                    {String.fromCharCode(65 + idx)}. {option}
                  </button>
                );
              })}
            </div>
            {answered && (
              <div className="quiz-explanation">
                {answers[q.id] === q.correctIndex ? t("quiz.correct") : t("quiz.wrong")}
                <br />
                {pick(q.explanation)}
              </div>
            )}
          </div>
        );
      })}

      {allAnswered && (
        <div className="card" style={{ textAlign: "center" }}>
          <h3 style={{ color: "#00d4ff", marginBottom: "0.5rem" }}>{t("quiz.result")}</h3>
          <p style={{ fontSize: "1.5rem", fontWeight: "bold" }}>
            {score} / {quizData.length}
          </p>
          <p style={{ color: "rgba(255,255,255,0.7)", fontSize: "0.9rem" }}>
            {t("quiz.more")}{" "}
            <a
              href="https://github.com/dennislee928/QASM/tree/main/pqc-study/docs/lectures"
              target="_blank"
              rel="noopener noreferrer"
              style={{ color: "#00d4ff" }}
            >
              pqc-study/docs/lectures/
            </a>
          </p>
          <div className="controls compact" style={{ justifyContent: "center" }}>
            <button onClick={() => setAnswers({})}>{t("quiz.reset")}</button>
          </div>
        </div>
      )}
    </div>
  );
}
