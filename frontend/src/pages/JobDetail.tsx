import { useQuery } from '@tanstack/react-query'
import { useParams, useNavigate } from 'react-router-dom'
import apiClient from '../api/client'
import { ArrowLeft, Copy, CheckCircle, AlertCircle, Clock } from 'lucide-react'
import { useState } from 'react'

export function JobDetail() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [copied, setCopied] = useState(false)

  const jobQuery = useQuery({
    queryKey: ['job', id],
    queryFn: () => apiClient.get(`/jobs/${id}`).then(r => r.data),
    refetchInterval: (data) => data?.status === 'running' ? 2000 : false,
  })

  const logsQuery = useQuery({
    queryKey: ['job-logs', id],
    queryFn: () => apiClient.get(`/jobs/${id}/logs`).then(r => r.data || []),
    refetchInterval: (data) => jobQuery.data?.status === 'running' ? 2000 : false,
  })

  const job = jobQuery.data
  const logs = logsQuery.data || []

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const getStatusIcon = (status: string) => {
    if (status === 'success') return <CheckCircle className="text-green-600" size={24} />
    if (status === 'failed') return <AlertCircle className="text-red-600" size={24} />
    if (status === 'running') return <Clock className="text-blue-600 animate-spin" size={24} />
    return <Clock className="text-gray-600" size={24} />
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'success':
        return 'bg-green-100 text-green-800'
      case 'failed':
        return 'bg-red-100 text-red-800'
      case 'running':
      case 'assigned':
        return 'bg-blue-100 text-blue-800'
      default:
        return 'bg-yellow-100 text-yellow-800'
    }
  }

  if (jobQuery.isLoading) {
    return <p className="text-gray-600">Loading job...</p>
  }

  if (!job) {
    return <p className="text-gray-600">Job not found</p>
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4 mb-6">
        <button
          onClick={() => navigate('/jobs')}
          className="text-gray-600 hover:text-gray-900 transition"
        >
          <ArrowLeft size={24} />
        </button>
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Job Details</h1>
          <p className="text-gray-600">Job ID: {job.id}</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-lg border p-6">
          <p className="text-sm text-gray-600 font-semibold mb-2">Status</p>
          <div className="flex items-center gap-3">
            {getStatusIcon(job.status)}
            <span className={`px-3 py-1 rounded text-sm font-medium ${getStatusColor(job.status)}`}>
              {job.status}
            </span>
          </div>
        </div>

        <div className="bg-white rounded-lg border p-6">
          <p className="text-sm text-gray-600 font-semibold mb-2">Device</p>
          <p className="text-lg font-medium text-gray-900">{job.device_id}</p>
        </div>

        <div className="bg-white rounded-lg border p-6">
          <p className="text-sm text-gray-600 font-semibold mb-2">Template</p>
          <p className="text-lg font-medium text-gray-900">{job.template_id || '-'}</p>
        </div>
      </div>

      {job.rendered_config && (
        <div className="bg-white rounded-lg border p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-bold text-gray-900">Rendered Configuration</h2>
            <button
              onClick={() => copyToClipboard(job.rendered_config)}
              className="flex items-center gap-2 text-blue-600 hover:text-blue-700 transition"
            >
              <Copy size={16} />
              {copied ? 'Copied!' : 'Copy'}
            </button>
          </div>
          <pre className="bg-gray-50 p-4 rounded border border-gray-200 text-sm text-gray-900 overflow-x-auto">
            {job.rendered_config}
          </pre>
        </div>
      )}

      <div className="bg-white rounded-lg border p-6">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Execution Logs</h2>
        <div className="bg-gray-950 rounded p-4 font-mono text-sm text-gray-100 max-h-96 overflow-y-auto space-y-1">
          {logs.length === 0 ? (
            <p className="text-gray-600">No logs yet</p>
          ) : (
            logs.map((log: any, idx: number) => (
              <div key={idx} className="flex gap-3">
                <span className="text-gray-600">{new Date(log.logged_at).toLocaleTimeString()}</span>
                <span className={log.level === 'ERROR' ? 'text-red-400' : 'text-green-400'}>
                  {log.message}
                </span>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  )
}
