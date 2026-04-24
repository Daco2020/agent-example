import { useState } from 'react'

type DocOut = {
  version: number
  content: string
  self_critique: string | null
  retries: number
}

type ValidatorResult = {
  passed?: boolean
  scores?: Record<string, number>
  weaknesses?: string[]
  feedback?: string
  rework_suggestion?: string
  error?: string
}

type FinalResult = {
  passed?: boolean
  violations?: Array<{ docs?: string[]; issue?: string }>
  concerns?: Array<{ area?: string; issue?: string }>
  error?: string
}

type GenerateResponse = {
  project_id: string
  step: string
  documents: Record<string, DocOut | null>
  validation_results: Record<string, ValidatorResult | null>
  final_check: Record<string, FinalResult> | null
}

const DOC_LABELS: Record<string, string> = {
  service_brief: 'Service Brief',
  mvp_scope: 'MVP Scope',
  user_flow: 'User Flow',
  build_plan: 'Build Plan',
  qa_plan: 'QA Plan',
}

const VALIDATOR_LABELS: Record<string, string> = {
  education: 'Education Check',
  tech: 'Tech Check',
  ux: 'UX Check',
  qa: 'QA Check',
}

const FINAL_LABELS: Record<string, string> = {
  consistency: '정합성',
  feasibility: '실행 가능성',
  education_effect: '교육 효과',
}

const SAMPLE_INPUT = {
  target: 'AI를 공부에 활용하지만 질문을 잘 못하는 중학생',
  problem: '막연한 질문으로 AI 답변 품질이 낮음',
  goal: '질문을 구체적으로 바꿔주는 코칭 챗봇 MVP',
  constraints: '마감 5/1, 3명 팀 (A: PM/기획, B: Frontend, C: Tech/AI), 평일 주간, 기획 초안 있음',
}

function PassBadge({ passed }: { passed?: boolean }) {
  if (passed === true) return <span className="badge pass">PASS</span>
  if (passed === false) return <span className="badge fail">FAIL</span>
  return <span className="badge muted">—</span>
}

function App() {
  const [input, setInput] = useState(SAMPLE_INPUT)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<GenerateResponse | null>(null)

  const onChange = (k: keyof typeof SAMPLE_INPUT) => (e: React.ChangeEvent<HTMLTextAreaElement | HTMLInputElement>) =>
    setInput({ ...input, [k]: e.target.value })

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError(null)
    setResult(null)
    setLoading(true)
    try {
      const res = await fetch('/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(input),
      })
      if (!res.ok) {
        const text = await res.text()
        throw new Error(`HTTP ${res.status}: ${text.slice(0, 300)}`)
      }
      const data: GenerateResponse = await res.json()
      setResult(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container">
      <h1>Platform Harness</h1>
      <p className="lead">서비스 아이디어 + 실행 제약을 입력하면 5개 기획 문서를 자동 생성합니다.</p>

      <form onSubmit={submit}>
        <label>
          타깃 사용자
          <textarea rows={2} value={input.target} onChange={onChange('target')} required />
        </label>
        <label>
          해결할 문제
          <textarea rows={2} value={input.problem} onChange={onChange('problem')} required />
        </label>
        <label>
          목표
          <textarea rows={2} value={input.goal} onChange={onChange('goal')} required />
        </label>
        <label>
          실행 제약 (마감 / 인원 / 스택 등)
          <textarea rows={2} value={input.constraints} onChange={onChange('constraints')} required />
        </label>
        <button type="submit" disabled={loading}>
          {loading ? '생성 중...' : '5문서 생성'}
        </button>
      </form>

      {loading && (
        <div className="status">
          <span className="spinner" />
          5개 문서 + 자체 점검 + 검증 + 재작업 1회 + Final Check까지 순차 실행 중. (보통 2~3분 소요)
        </div>
      )}

      {error && (
        <div className="status error">
          <strong>에러:</strong> {error}
        </div>
      )}

      {result && (
        <>
          <div className="status done">
            <strong>완료.</strong> project_id: <code>{result.project_id}</code> · step: <code>{result.step}</code>
          </div>

          <h2>5문서</h2>
          {Object.entries(DOC_LABELS).map(([key, label]) => {
            const doc = result.documents[key]
            if (!doc) return (
              <details key={key} className="section-card"><summary>{label} <span className="badge muted">없음</span></summary></details>
            )
            return (
              <details key={key}>
                <summary>
                  {label}
                  <span className="badge muted">v{doc.version}</span>
                  {doc.retries > 0 && <span className="badge muted">rework {doc.retries}회</span>}
                </summary>
                <div className="doc-body">{doc.content}</div>
                {doc.self_critique && (
                  <details style={{ margin: '0 12px 12px', borderColor: '#fde68a', background: '#fffbeb' }}>
                    <summary>self-critique 보기</summary>
                    <div className="doc-body">{doc.self_critique}</div>
                  </details>
                )}
              </details>
            )
          })}

          <h2>Validator (4종)</h2>
          {Object.entries(VALIDATOR_LABELS).map(([key, label]) => {
            const v = result.validation_results[key]
            if (!v) return null
            return (
              <details key={key} className="section-card">
                <summary>
                  {label} <PassBadge passed={v.passed} />
                  {v.scores && (
                    <span className="scores" style={{ marginLeft: 8 }}>
                      {Object.entries(v.scores).map(([k, val]) => (
                        <span key={k} className="score">{k}: {val}</span>
                      ))}
                    </span>
                  )}
                </summary>
                <div className="doc-body">
                  {v.error && <p style={{ color: '#991b1b' }}>error: {v.error}</p>}
                  {v.weaknesses && v.weaknesses.length > 0 && (
                    <>
                      <strong>약점:</strong>
                      <ul>{v.weaknesses.map((w, i) => <li key={i}>{w}</li>)}</ul>
                    </>
                  )}
                  {v.feedback && (<><strong>feedback:</strong><p>{v.feedback}</p></>)}
                  {v.rework_suggestion && (<><strong>rework_suggestion:</strong><p>{v.rework_suggestion}</p></>)}
                </div>
              </details>
            )
          })}

          {result.final_check && (
            <>
              <h2>Final Check (3종)</h2>
              {Object.entries(FINAL_LABELS).map(([key, label]) => {
                const f = result.final_check?.[key]
                if (!f) return null
                const issues = f.violations || f.concerns || []
                return (
                  <details key={key} className="section-card">
                    <summary>{label} <PassBadge passed={f.passed} /> <span className="badge muted">{issues.length}건</span></summary>
                    <div className="doc-body">
                      {f.error && <p style={{ color: '#991b1b' }}>error: {f.error}</p>}
                      {issues.length > 0 && (
                        <ul>
                          {issues.map((it, i) => (
                            <li key={i}>
                              {('docs' in it && it.docs) && <em>[{it.docs.join(', ')}]</em>}
                              {('area' in it && it.area) && <em>[{it.area}]</em>} {it.issue}
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>
                  </details>
                )
              })}
            </>
          )}
        </>
      )}
    </div>
  )
}

export default App
