
import { useState, useEffect, useRef } from "react";
import "./ChatBot.css";



export default function ChatBot({ babyId, request }) {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "Halo, aku Littly. Tanyakan kapan mulai MPASI, tekstur, frekuensi makan atau variasi pangan. Hindari memasukkan data pribadi."
    }
  ]);

  const [useGemini, setUseGemini] = useState(false);
  const thread = useRef(null);
  useEffect(() => {
    thread.current.scrollTop = thread.current.scrollHeight;
  }, [messages]);

  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  async function sendMessage(e) {
    e.preventDefault();

    const message = input.trim();
    if (!message || loading) return;

    setMessages((prev) => [
      ...prev,
      { role: "user", text: message }
    ]);
    setInput("");
    setLoading(true);

    try {
      const data = await request("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, baby_id: Number(babyId), use_gemini: useGemini })
      });

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: data.reply,
          urgent: data.emergency_alert,
          source: data.source,
          mode: data.mode
        }
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: "Maaf, chatbot belum dapat terhubung. Pastikan backend LITTLEBITES sedang berjalan."
        }
      ]);
      console.error("Chat error:", error);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="littlebites-chat">
      <div className="chat-header">
        <div className="chat-avatar">🍼</div>
        <div>
          <h2>LITTLEBITES Assistant</h2>
          <span>Asisten MPASI pintar</span>
        </div>
      </div>

      <div className="chat-messages" ref={thread} role="log">
        {messages.map((message, index) => (
          <div
            key={index}
            className={`chat-message ${message.role}`}
          >
            {message.urgent ? <strong role="alert">{message.text}</strong> : message.text}
            {message.source && <footer>
              <a href={message.source} target="_blank" rel="noreferrer">Panduan WHO</a>
              {message.mode === "gemini_topic" ? " · Topik dipilih Gemini" : " · Panduan lokal"}
            </footer>}
          </div>
        ))}

        {loading && (
          <div className="chat-message assistant">
            LITTLEBITES sedang mengetik...
          </div>
        )}
      </div>

      <label className="chat-consent">
        <input type="checkbox" checked={useGemini} onChange={e => setUseGemini(e.target.checked)} />
        Kirim pertanyaan ke Google Gemini untuk memilih topik. Tanpa centang, gunakan panduan lokal.
      </label>
      <form className="chat-input-area" onSubmit={sendMessage}>
        <input
          type="text" maxLength={500} aria-label="Pertanyaan untuk Littly"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Tanyakan seputar MPASI..."
          disabled={loading}
        />

        <button type="submit" disabled={loading || !input.trim()}>
          {loading ? "..." : "Kirim"}
        </button>
      </form>
    </div>
  );
}
