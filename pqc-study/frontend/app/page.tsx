"use client";

import { useEffect, useState } from "react";
import Quiz from "@/components/Quiz";
import LatticeLab from "@/components/LatticeLab";
import LwePlayground from "@/components/LwePlayground";
import LangToggle from "@/components/LangToggle";
import { useI18n } from "@/lib/i18n/I18nProvider";
import type { Basis2 } from "@/lib/lattice";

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

const toBasis = (m: number[][]): Basis2 => [
  [m[0][0], m[0][1]],
  [m[1][0], m[1][1]],
];

export default function Home() {
  const { t } = useI18n();
  const [fixtures, setFixtures] = useState<LatticeFixtures | null>(null);

  useEffect(() => {
    fetch("/lattice-fixtures.json")
      .then((res) => res.json())
      .then((data) => setFixtures(data))
      .catch((err) => console.error("Failed to load fixtures:", err));
  }, []);

  return (
    <main>
      <header className="page-header">
        <h1>QASM — PQC Teaching Lab</h1>
        <LangToggle />
      </header>

      <p>{t("intro")}</p>

      <div className="banner">{t("banner")}</div>

      <h2>{t("lat.h2")}</h2>
      {fixtures ? (
        <LatticeLab
          good={toBasis(fixtures.lattice2d.good_basis)}
          bad={toBasis(fixtures.lattice2d.bad_basis)}
        />
      ) : (
        <div className="scene-loading">{t("loadingFixtures")}</div>
      )}

      <h2>{t("lwe.h2")}</h2>
      <LwePlayground />

      <h2>{t("quiz.h2")}</h2>
      <Quiz />

      <footer className="footer">
        <p>
          {t("footer.source")}
          <a href="https://github.com/dennislee928/QASM" target="_blank" rel="noopener noreferrer">
            https://github.com/dennislee928/QASM
          </a>
        </p>
        <p style={{ marginTop: "0.5rem" }}>{t("footer.data")}</p>
      </footer>
    </main>
  );
}
