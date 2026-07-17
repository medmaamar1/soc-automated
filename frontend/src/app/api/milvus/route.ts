import { NextResponse } from 'next/server';

const RAG_BRAIN_URL = process.env.RAG_BRAIN_URL || 'http://rag_brain:8501';
const MILVUS_API_URL = process.env.MILVUS_API_URL || 'http://milvus:19530';

export async function GET(req: Request) {
  try {
    const { searchParams } = new URL(req.url);
    const collection = searchParams.get('collection') || 'nvd_cve';
    const top_k = parseInt(searchParams.get('top_k') || '20');
    const query = searchParams.get('query') || '';
    
    // First check if Milvus is accessible
    const milvusHealth = await fetch(`${MILVUS_API_URL}/healthz`, { signal: AbortSignal.timeout(3000) }).catch(() => null);
    if (!milvusHealth) {
      return NextResponse.json({ error: 'Milvus service unavailable', status: 'unavailable' }, { status: 503 });
    }
    
    // Fetch real data from rag_brain
    const ragUrl = `${RAG_BRAIN_URL}/milvus/items?collection=${collection}&top_k=${top_k}&query=${encodeURIComponent(query)}`;
    const ragResponse = await fetch(ragUrl, { signal: AbortSignal.timeout(10000) });
    
    if (!ragResponse.ok) {
      throw new Error(`RAG Brain error: ${ragResponse.status}`);
    }
    
    const items = await ragResponse.json();
    
    return NextResponse.json({
      status: 'available',
      message: 'Data from Milvus',
      collection,
      items
    });
  } catch (error) {
    console.error('Milvus API error:', error);
    return NextResponse.json({ error: 'Failed to fetch from Milvus', details: String(error), status: 'unavailable' }, { status: 503 });
  }
}
