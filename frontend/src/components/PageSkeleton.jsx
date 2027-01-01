import React from 'react'
import { useLocation } from 'react-router-dom'
import './PageSkeleton.css'

export function SkeletonBlock({ className = '' }) {
  return <span className={`skeleton-block ${className}`} aria-hidden="true" />
}

export function SkeletonList({ rows = 3, label = 'Loading items' }) {
  return <div className="skeleton-list" role="status" aria-label={label}>
    {Array.from({ length: rows }, (_, index) => <div className="skeleton-list-row" key={index}>
      <SkeletonBlock className="skeleton-list-icon" />
      <div className="skeleton-list-copy"><SkeletonBlock /><SkeletonBlock /></div>
      <SkeletonBlock className="skeleton-list-end" />
    </div>)}
  </div>
}

export default function PageSkeleton({ variant, compact = false, label = 'Loading page' }) {
  const { pathname } = useLocation()
  const page = variant || (pathname === '/account' ? 'account' : pathname === '/past-meetings' ? 'meetings' : 'default')

  return <div className={`page-skeleton page-skeleton--${page}${compact ? ' is-compact' : ''}`} role="status" aria-label={label}>
    {!compact && <header className="page-skeleton-heading"><SkeletonBlock /><SkeletonBlock /><SkeletonBlock /></header>}
    <div className="page-skeleton-grid" aria-hidden="true">
      <div className="page-skeleton-card page-skeleton-card--side">
        <SkeletonBlock className="page-skeleton-avatar" />
        <SkeletonBlock /><SkeletonBlock className="is-short" />
        <SkeletonBlock className="page-skeleton-row" />
        <SkeletonBlock className="page-skeleton-row" />
        <SkeletonBlock className="page-skeleton-row" />
      </div>
      <div className="page-skeleton-main">
        <div className="page-skeleton-card"><SkeletonBlock /><SkeletonBlock className="is-short" /><SkeletonBlock className="page-skeleton-large" /></div>
        <div className="page-skeleton-card"><SkeletonBlock /><SkeletonBlock className="is-short" /><SkeletonBlock className="page-skeleton-row" /></div>
      </div>
    </div>
  </div>
}
