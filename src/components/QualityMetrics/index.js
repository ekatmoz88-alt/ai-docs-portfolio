import React, { useState } from 'react';
import styles from './styles.module.css';

const metrics = [
  {
    value: '19',
    label: 'pytest checks',
    detail: '19 тестов собрано в текущем наборе tests/. Они проверяют AI QA-валидатор, целостность документации и OpenAPI-контракты.',
    source: 'https://github.com/ekatmoz88-alt/ai-docs-portfolio/tree/main/tests',
    sourceLabel: 'Открыть тесты',
  },
  {
    value: '3',
    label: 'OpenAPI specs',
    detail: 'В репозитории находятся три спецификации: DocFlow AI Sandbox API, Orders API и Consent Registry & Audit API. Контракты проходят линтинг Spectral в CI.',
    source: 'https://github.com/ekatmoz88-alt/ai-docs-portfolio/tree/main/specs',
    sourceLabel: 'Открыть спецификации',
  },
  {
    value: '4',
    label: 'Spectral error rules',
    detail: 'Включены operation-description, operation-operationId, operation-tags и oas3-valid-schema-example. Правило info-contact отключено.',
    source: 'https://github.com/ekatmoz88-alt/ai-docs-portfolio/blob/main/.spectral.yaml',
    sourceLabel: 'Открыть конфигурацию',
  },
  {
    value: '2 / 4',
    label: 'Workflow jobs / validation layers',
    detail: 'В workflow два jobs: quality-gate-and-build и deploy. Четыре слоя контроля: Spectral contract lint, pytest AI QA and documentation integrity, Docusaurus build and link gate, controlled GitHub Pages deployment after green CI.',
    source: 'https://github.com/ekatmoz88-alt/ai-docs-portfolio/blob/main/.github/workflows/deploy-docs.yml',
    sourceLabel: 'Открыть workflow',
  },
];

export default function QualityMetrics() {
  const [activeMetric, setActiveMetric] = useState(null);

  return (
    <section className={styles.metrics} aria-label="Repository quality metrics">
      <div className={styles.grid}>
        {metrics.map((metric, index) => {
          const isActive = activeMetric === index;
          return (
            <button
              className={`${styles.metric} ${isActive ? styles.active : ''}`}
              key={metric.label}
              type="button"
              aria-expanded={isActive}
              onClick={() => setActiveMetric(isActive ? null : index)}
            >
              <span className={styles.value}>{metric.value}</span>
              <span className={styles.label}>{metric.label}</span>
              <span className={styles.hint}>{isActive ? 'Скрыть детали' : 'Показать детали'}</span>
            </button>
          );
        })}
      </div>
      {activeMetric !== null && (
        <div className={styles.detail} aria-live="polite">
          <p>{metrics[activeMetric].detail}</p>
          <a href={metrics[activeMetric].source} target="_blank" rel="noreferrer">
            {metrics[activeMetric].sourceLabel}
          </a>
        </div>
      )}
      <p className={styles.note}>
        Значения отражают текущую конфигурацию репозитория и результат локального сбора тестов,
        а не производственную телеметрию. Нажми на карточку, чтобы увидеть источник.
      </p>
    </section>
  );
}
