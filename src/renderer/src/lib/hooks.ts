import { useEffect, useState } from 'react'
import type { FolderNode } from '@shared/ipc'
import { engineApi } from './api'
import { useEngine } from '@/store/engine'

export function flattenFolders(node: FolderNode, out: { path: string; count: number; depth: number }[] = [], depth = 0) {
  if (node.path) out.push({ path: node.path, count: node.count, depth })
  for (const c of node.children) flattenFolders(c, out, node.path ? depth + 1 : depth)
  return out
}

// Every Library row mounts a KeepDialog, so hundreds of consumers mount at once. Each starting
// its own request flooded the engine's worker threads for minutes (and, while /status was a
// threadpool handler, made the app think the engine had died). Concurrent callers for the same
// library version share one in-flight request; it isn't cached afterwards, so a later mount
// still sees folders changed outside the app.
let inflight: { version: number; promise: Promise<FolderNode> } | null = null

function fetchTree(version: number): Promise<FolderNode> {
  if (inflight?.version !== version) {
    const promise = engineApi.tree()
    const entry = { version, promise }
    inflight = entry
    void promise.catch(() => undefined).finally(() => {
      if (inflight === entry) inflight = null
    })
  }
  return inflight.promise
}

/** Library folder tree, refreshed on library events. */
export function useLibraryTree(): FolderNode | null {
  const version = useEngine((s) => s.libraryVersion)
  const ready = useEngine((s) => s.phase === 'ready')
  const [tree, setTree] = useState<FolderNode | null>(null)
  useEffect(() => {
    if (!ready) return
    let live = true
    fetchTree(version)
      .then((t) => live && setTree(t))
      .catch(() => undefined)
    return () => {
      live = false
    }
  }, [version, ready])
  return tree
}
