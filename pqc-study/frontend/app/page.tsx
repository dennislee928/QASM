"use client";

import { useState, useEffect } from "react";
import dynamic from "next/dynamic";
import Quiz from "@/components/Quiz";

const LatticeScene = dynamic(() => import("@/components/LatticeScene"), {
  ssr: false,
  loading: () => (
    <div
      style={{
        height: 500,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        background: "rgba(0,0,0,0.5)",
        borderRadius: 12,
      }}
    >
      載入 3D 場景...
    </div>
  ),
});

interface LatticeFixtures {
  version: string;
  seed: number;
  disclaimer: string;
  source_repo: string;
  lattice2d: {
    good_basis: number[][];
    bad_basis: number[][];
    unimodular_U: number[][];
    target: number[] | null;
    closest: number[] | null;
  };
}

export default function Home() {
  const [fixtures, setFixtures] = useState<LatticeFixtures | null>(null);
  const [showBadBasis, setShowBadBasis] = useState(false);

  useEffect(() => {
    fetch("/lattice-fixtures.json")
      .then((res) => res.json())
      .then((data) => setFixtures(data))
      .catch((err) => console.error("Failed to load fixtures:", err));
  }, []);

  return (
    <main>
      <h1>QASM — PQC Teaching Lab</h1>

      <p>
        這是一個後量子密碼學 (Post-Quantum Cryptography, PQC)
        的教學示範平台。透過視覺化的 3D 格 (lattice)
        模型與互動式測驗，幫助理解格密碼的核心概念：basis、格點、以及為什麼
        &quot;bad basis&quot; 讓 Closest Vector Problem (CVP) 變得困難。
      </p>

      <div className="banner">
        ⚠️ Educational demo, not production crypto / 教學示範，非正式加密實作
      </div>

      <h2>互動式格視覺化 (Lattice Visualization)</h2>

      {fixtures && (
        <>
          <div className="controls">
            <button
              className={!showBadBasis ? "active" : ""}
              onClick={() => setShowBadBasis(false)}
            >
              Good Basis (短、近正交)
            </button>
            <button
              className={showBadBasis ? "active" : ""}
              onClick={() => setShowBadBasis(true)}
            >
              Bad Basis (長、近平行)
            </button>
          </div>

          <div className="legend">
            <div className="legend-item">
              <div
                className="legend-color"
                style={{ background: "#00ff88" }}
              />
              <span>Basis 向量 1</span>
            </div>
            <div className="legend-item">
              <div
                className="legend-color"
                style={{ background: "#ff6600" }}
              />
              <span>Basis 向量 2</span>
            </div>
            <div className="legend-item">
              <div
                className="legend-color"
                style={{ background: "#ffffff" }}
              />
              <span>格點 (Lattice Points)</span>
            </div>
            <div className="legend-item">
              <div
                className="legend-color"
                style={{ background: "rgba(0,212,255,0.3)" }}
              />
              <span>Fundamental Parallelepiped</span>
            </div>
          </div>

          <div className="scene-container">
            <LatticeScene
              goodBasis={fixtures.lattice2d.good_basis}
              badBasis={fixtures.lattice2d.bad_basis}
              showBadBasis={showBadBasis}
            />
          </div>

          <div className="caption">
            n≤3 為 toy 示意，實際安全性來自高維，非真實參數；educational demo,
            not production crypto
          </div>

          <div className="card">
            <h3 style={{ marginBottom: "0.5rem", color: "#00d4ff" }}>
              為什麼兩組 Basis 生成同一個格？
            </h3>
            <p style={{ fontSize: "0.9rem", marginBottom: "0.5rem" }}>
              Good basis <code>g₁=(2,1), g₂=(−1,3)</code> 與 Bad basis{" "}
              <code>b₁=(7,14), b₂=(4,9)</code> 透過 unimodular matrix U (det=1)
              轉換：
              <code style={{ marginLeft: "0.5rem" }}>
                B_bad = B_good × U, U=[[5,3],[3,2]]
              </code>
            </p>
            <p style={{ fontSize: "0.9rem" }}>
              兩者的 |det| = 7 相同（fundamental parallelepiped 面積不變），但
              bad basis 的向量更長、更接近平行，使得 Babai rounding 解 CVP
              時容易落到錯誤的格點。
            </p>
          </div>
        </>
      )}

      <h2>PQC 知識測驗</h2>

      <Quiz />

      <footer className="footer">
        <p>
          原始碼：
          <a
            href="https://github.com/dennislee928/QASM"
            target="_blank"
            rel="noopener noreferrer"
          >
            https://github.com/dennislee928/QASM
          </a>
        </p>
        <p style={{ marginTop: "0.5rem" }}>
          資料來源：pqc-study/docs/lectures/ 講義 (經 fact-check
          修正後版本)、pqc-study/frontend-fixtures/
        </p>
      </footer>
    </main>
  );
}
