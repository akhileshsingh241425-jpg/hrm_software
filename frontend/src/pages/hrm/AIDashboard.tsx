import { useState, useEffect } from 'react'
import { aiApi } from '../../services/api'
import { Brain, AlertTriangle, TrendingUp, Target, DollarSign, MessageSquare, Users, BarChart3, Shield, Zap, Activity, BookOpen, Clock, Heart } from 'lucide-react'

export default function AIDashboard() {
  const [data, setData] = useState<any>(null)
  const [chatInput, setChatInput] = useState('')
  const [chatResp, setChatResp] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    aiApi.dashboard().then(r => setData(r.data.data)).finally(() => setLoading(false))
  }, [])

  const askChatbot = async () => {
    if (!chatInput.trim()) return
    setChatResp('Thinking...')
    try {
      const r = await aiApi.chatbot(chatInput)
      setChatResp(r.data.data.answer)
    } catch { setChatResp('Sorry, try again.') }
  }

  if (loading) return (
    <div className="space-y-4 animate-pulse">
      {Array(6).fill(0).map((_, i) => <div key={i} className="h-24 bg-gray-200 rounded-xl" />)}
    </div>
  )

  if (!data) return <div className="text-center py-20 text-gray-400">Failed to load AI insights</div>

  const a = data.attrition
  const e = data.engagement
  const p = data.performance
  const sg = data.skills_gap
  const anom = data.anomalies
  const sent = data.sentiment

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
          <Brain className="w-6 h-6 text-indigo-600" /> AI Intelligence Hub
        </h2>
        <p className="text-sm text-gray-500">ML-powered insights · Predictive analytics · Smart automation</p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-gradient-to-br from-rose-50 to-white rounded-xl border border-rose-100 p-4 shadow-sm">
          <div className="flex items-center justify-between">
            <div className="w-10 h-10 bg-rose-100 rounded-lg flex items-center justify-center"><AlertTriangle className="w-5 h-5 text-rose-600" /></div>
            <span className="text-xs font-medium text-rose-600 bg-rose-50 px-2 py-0.5 rounded-full">{a.summary.high_risk} high</span>
          </div>
          <div className="mt-3 text-2xl font-bold text-gray-900">{a.summary.medium_risk + a.summary.high_risk}</div>
          <div className="text-xs text-gray-500">At Risk Employees</div>
        </div>
        <div className="bg-gradient-to-br from-emerald-50 to-white rounded-xl border border-emerald-100 p-4 shadow-sm">
          <div className="flex items-center justify-between">
            <div className="w-10 h-10 bg-emerald-100 rounded-lg flex items-center justify-center"><Users className="w-5 h-5 text-emerald-600" /></div>
            <span className="text-xs font-medium text-emerald-600 bg-emerald-50 px-2 py-0.5 rounded-full">{e.member_count} staff</span>
          </div>
          <div className="mt-3 text-2xl font-bold text-gray-900">{e.team_engagement}%</div>
          <div className="text-xs text-gray-500">Team Engagement</div>
        </div>
        <div className="bg-gradient-to-br from-blue-50 to-white rounded-xl border border-blue-100 p-4 shadow-sm">
          <div className="flex items-center justify-between">
            <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center"><TrendingUp className="w-5 h-5 text-blue-600" /></div>
            <span className="text-xs font-medium text-blue-600 bg-blue-50 px-2 py-0.5 rounded-full">{p.average_rating}/5</span>
          </div>
          <div className="mt-3 text-2xl font-bold text-gray-900">{sg.needs_training}</div>
          <div className="text-xs text-gray-500">Need Training</div>
        </div>
        <div className="bg-gradient-to-br from-amber-50 to-white rounded-xl border border-amber-100 p-4 shadow-sm">
          <div className="flex items-center justify-between">
            <div className="w-10 h-10 bg-amber-100 rounded-lg flex items-center justify-center"><DollarSign className="w-5 h-5 text-amber-600" /></div>
            <span className="text-xs font-medium text-amber-600 bg-amber-50 px-2 py-0.5 rounded-full">{anom.expense} flagged</span>
          </div>
          <div className="mt-3 text-2xl font-bold text-gray-900">{sent.positive_pct}%</div>
          <div className="text-xs text-gray-500">Positive Sentiment</div>
        </div>
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Attrition Prediction */}
        <div className="bg-white rounded-xl border shadow-sm p-5">
          <div className="flex items-center gap-2 mb-4"><Shield className="w-5 h-5 text-rose-600" /><h3 className="font-semibold">Attrition Risk</h3></div>
          <div className="space-y-2">
            {a.predictions.slice(0, 5).map((r: any) => (
              <div key={r.employee_id} className="flex items-center justify-between p-2 rounded-lg hover:bg-gray-50">
                <div>
                  <div className="text-sm font-medium">{r.employee_name}</div>
                  <div className="text-xs text-gray-500">{r.risk_level} · {r.factors.slice(0, 2).join(', ')}</div>
                </div>
                <div className={`text-sm font-bold px-2 py-1 rounded ${r.risk_level === 'high' ? 'bg-red-100 text-red-700' : r.risk_level === 'medium' ? 'bg-amber-100 text-amber-700' : 'bg-green-100 text-green-700'}`}>
                  {r.risk_score}%
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Engagement */}
        <div className="bg-white rounded-xl border shadow-sm p-5">
          <div className="flex items-center gap-2 mb-4"><Heart className="w-5 h-5 text-emerald-600" /><h3 className="font-semibold">Engagement Distribution</h3></div>
          <div className="space-y-3">
            {Object.entries(e.distribution || {}).map(([k, v]: any) => (
              <div key={k}>
                <div className="flex justify-between text-sm mb-1">
                  <span className="capitalize">{k.replace('_', ' ')}</span>
                  <span className="font-medium">{v}</span>
                </div>
                <div className="w-full bg-gray-100 rounded-full h-2">
                  <div className={`h-2 rounded-full transition-all ${k === 'highly_engaged' ? 'bg-green-500' : k === 'engaged' ? 'bg-emerald-400' : k === 'neutral' ? 'bg-amber-400' : k === 'disengaged' ? 'bg-orange-400' : 'bg-red-500'}`}
                    style={{ width: `${e.member_count ? (v / e.member_count) * 100 : 0}%` }} />
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Performance */}
        <div className="bg-white rounded-xl border shadow-sm p-5">
          <div className="flex items-center gap-2 mb-4"><Zap className="w-5 h-5 text-blue-600" /><h3 className="font-semibold">Top Performers</h3></div>
          <div className="space-y-2">
            {p.top_performers?.map((r: any) => (
              <div key={r.employee_id} className="flex items-center justify-between p-2 rounded-lg hover:bg-gray-50">
                <div>
                  <div className="text-sm font-medium">{r.employee_name}</div>
                  <div className="text-xs text-gray-500">{r.predicted_category}</div>
                </div>
                <div className="text-sm font-bold text-indigo-600">{r.predicted_rating}</div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Skills Gap */}
        <div className="bg-white rounded-xl border shadow-sm p-5">
          <div className="flex items-center gap-2 mb-4"><BookOpen className="w-5 h-5 text-purple-600" /><h3 className="font-semibold">Skills Gap Analysis</h3></div>
          <div className="flex items-center gap-6 mb-4">
            <div className="text-center"><div className="text-3xl font-bold text-red-500">{sg.needs_training}</div><div className="text-xs text-gray-500">Needs Training</div></div>
            <div className="text-center"><div className="text-3xl font-bold text-amber-500">{sg.total - sg.needs_training - (sg.ready || 0)}</div><div className="text-xs text-gray-500">Moderate</div></div>
            <div className="text-center"><div className="text-3xl font-bold text-green-500">{sg.ready || 0}</div><div className="text-xs text-gray-500">Ready</div></div>
          </div>
          <div className="w-full bg-gray-100 rounded-full h-3">
            <div className="h-3 rounded-full bg-gradient-to-r from-red-500 via-amber-400 to-green-500"
              style={{ width: '100%' }} />
          </div>
        </div>

        {/* Anomalies */}
        <div className="bg-white rounded-xl border shadow-sm p-5">
          <div className="flex items-center gap-2 mb-4"><Activity className="w-5 h-5 text-amber-600" /><h3 className="font-semibold">Anomaly Detection</h3></div>
          <div className="grid grid-cols-2 gap-4">
            <div className="bg-amber-50 rounded-lg p-4 text-center">
              <div className="text-2xl font-bold text-amber-600">{anom.expense}</div>
              <div className="text-xs text-gray-600">Expense Anomalies</div>
            </div>
            <div className="bg-blue-50 rounded-lg p-4 text-center">
              <div className="text-2xl font-bold text-blue-600">{anom.total_expense}</div>
              <div className="text-xs text-gray-600">Total Claims</div>
            </div>
          </div>
        </div>
      </div>

      {/* Chatbot */}
      <div className="bg-white rounded-xl border shadow-sm p-5">
        <div className="flex items-center gap-2 mb-4"><MessageSquare className="w-5 h-5 text-indigo-600" /><h3 className="font-semibold">AI HR Assistant</h3></div>
        <div className="flex gap-2">
          <input value={chatInput} onChange={e => setChatInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && askChatbot()}
            placeholder="Ask me anything about HR policies..."
            className="flex-1 border rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500" />
          <button onClick={askChatbot} className="bg-indigo-600 text-white px-4 py-2 rounded-lg text-sm hover:bg-indigo-700 transition-colors">Ask</button>
        </div>
        {chatResp && (
          <div className="mt-3 p-3 bg-indigo-50 rounded-lg text-sm text-gray-700">
            <span className="font-medium text-indigo-600">AI:</span> {chatResp}
          </div>
        )}
      </div>
    </div>
  )
}
