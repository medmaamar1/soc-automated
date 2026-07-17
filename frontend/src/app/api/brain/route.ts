import { NextResponse } from 'next/server';

export async function POST(req: Request) {
  try {
    const data_in = await req.json();
    const { message, sessionId = 'default-session' } = data_in;

    const backend = process.env.BACKEND_URL || 'http://backend:8000/api/brain/chat';
    
    const response = await fetch(backend, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ message, sessionId }),
    });

    const data = await response.json();
    return NextResponse.json({ reply: 'PROXY_OK:' + JSON.stringify(data) });
  } catch (error) {
    return NextResponse.json({ reply: 'PROXY_ERR:' + String(error) });
  }
}
