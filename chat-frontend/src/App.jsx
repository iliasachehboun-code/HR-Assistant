import { useState } from "react";

function App() {
  const [message, setMessage] = useState("");
  const [response, setResponse] = useState("");
  const [loading, setLoading] = useState(false);

  const sendMessage = async () => {
    if (!message.trim()) return;
    setLoading(true);

    try {
      const res = await fetch("http://127.0.0.1:8000/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message,
          employee_id: "ILI001",
          full_name: "Iliass Achehboun"
        }),
      });

      const data = await res.json();
      setResponse(data.reply || "⚠️ Pas de réponse du serveur.");
    } catch (err) {
      setResponse("❌ Erreur de connexion au backend.");
    } finally {
      setLoading(false);
      setMessage("");
    }
  };

  return (
    <div className="h-screen flex flex-col items-center justify-center bg-gray-100 font-sans">
      <div className="w-full max-w-2xl bg-white shadow-lg rounded-xl p-6">
        <h1 className="text-2xl font-bold mb-4 text-center text-indigo-600">
          HR Assistant 💼
        </h1>

        <div className="flex gap-2">
          <input
            type="text"
            className="flex-1 border rounded-lg px-3 py-2 outline-none focus:ring-2 focus:ring-indigo-400"
            placeholder="Pose une question... (ex: holiday balance)"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && sendMessage()}
          />
          <button
            onClick={sendMessage}
            disabled={loading}
            className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:bg-gray-400"
          >
            {loading ? "..." : "Envoyer"}
          </button>
        </div>

        {response && (
          <div className="mt-4 p-4 bg-gray-50 border rounded-lg">
            <p className="text-gray-700">{response}</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
