import { NextResponse } from 'next/server';

export async function POST(req: Request) {
  try {
    const { message, sessionId = 'default-session' } = await req.json();
    const backend = process.env.BACKEND_URL || 'http://backend:8000';
    console.log('DEBUG: Using backend URL:', backend);
    const response = await fetch(backend + '/api/brain/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, sessionId }),
    });

    if (!response.ok) {
      return NextResponse.json({ reply: 'Backend status: ' + response.status });
    }

    const data = await response.json();
    return NextResponse.json(data);
  } catch {
    return NextResponse.json({ reply: 'Failed to connect to backend server' });
  }
}
