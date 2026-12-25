// node asr.mjs <папка с NN.mp3> — распознаёт каждую реплику, пишет NN.asr.json (слова с таймкодами)
import { pipeline, env } from '@huggingface/transformers'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { execFileSync } from 'child_process';
const dir = process.argv[2]; env.localModelPath = path.join(path.dirname(createRequire(import.meta.url).resolve('sts-whisper-small/package.json')), 'models') + '/'; env.allowRemoteModels = false;
const asr = await pipeline('automatic-speech-recognition', 'Xenova/whisper-small', { dtype: 'q8' });
for (const f of fs.readdirSync(dir).filter(f => /^\d+\.mp3$/.test(f)).sort()) {
  const o = path.join(dir, f.replace('.mp3', '.asr.json')); if (fs.existsSync(o) && fs.statSync(o).mtimeMs > fs.statSync(path.join(dir, f)).mtimeMs) continue;
  const b = execFileSync('ffmpeg', ['-v', 'error', '-i', path.join(dir, f), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], { maxBuffer: 1e9 }); const a = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length));
  const r = await asr(a, { language: 'russian', task: 'transcribe', return_timestamps: 'word' }); fs.writeFileSync(o, JSON.stringify({ dur: a.length / 16000, text: r.text.trim(), words: r.chunks.map(c => [c.text.trim(), c.timestamp[0], c.timestamp[1] ?? a.length / 16000]) })); console.log(f, (a.length / 16000).toFixed(2), r.text.trim());
}
