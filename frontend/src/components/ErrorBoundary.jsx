import React from 'react'

export class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props)
    this.state = { hasError: false, error: null }
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error }
  }

  componentDidCatch(error, info) {
    console.error('ResearchMate: ErrorBoundary caught', error, info)
  }

  render() {
    if (this.state.hasError) {
      return (
        <div style={{ padding: 24 }}>
          <h2 style={{ color: '#b91c1c' }}>An error occurred rendering the app</h2>
          <pre style={{ whiteSpace: 'pre-wrap', color: '#111' }}>{String(this.state.error)}</pre>
          <p>Please check the DevTools Console for details.</p>
        </div>
      )
    }

    return this.props.children
  }
}

export default ErrorBoundary
