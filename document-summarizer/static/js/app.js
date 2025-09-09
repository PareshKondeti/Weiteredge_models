const $ = (id) => document.getElementById(id);

async function postFormData(url, formData) {
  const res = await fetch(url, { method: 'POST', body: formData });
  if (!res.ok) throw new Error((await res.json()).error || 'Request failed');
  return res.json();
}

function setStatus(text) { $("status").textContent = text; }

function renderSummary(summary) {
  const el = $("summaryOutput");
  const { extractive, abstractive, key_points } = summary;
  let html = '';
  if (abstractive) {
    html += `<p>${abstractive}</p>`;
  }
  if (key_points && key_points.length) {
    html += '<hr><small>Key Points:</small><ul>' + key_points.map(p => `<li>${p}</li>`).join('') + '</ul>';
  }
  if (extractive && extractive.length) {
    html += '<hr><details><summary>Extractive</summary><ul>' + extractive.map(s => `<li>${s}</li>`).join('') + '</ul></details>';
  }
  el.innerHTML = html || '<em>No summary produced.</em>';
}

function renderAnalysis(analysis) {
  const el = $("analysisOutput");
  const { sentiment, keywords, entities } = analysis || {};
  let html = '';
  if (sentiment) {
    html += `<div><strong>Sentiment:</strong> ${sentiment.label} (${(sentiment.confidence*100).toFixed(1)}%)</div>`;
  }
  if (keywords && keywords.length) {
    html += `<div class="mt-2"><strong>Keywords:</strong> ${keywords.map(k => `<span class="badge text-bg-secondary me-1">${k}</span>`).join('')}</div>`;
  }
  if (entities && Object.keys(entities).length) {
    html += '<div class="mt-2"><strong>Entities:</strong>';
    for (const [label, vals] of Object.entries(entities)) {
      html += `<div><small>${label}</small>: ${vals.join(', ')}</div>`;
    }
    html += '</div>';
  }
  el.innerHTML = html || '<em>No analysis.</em>';
}

$("btnAnalyze").addEventListener("click", async () => {
  setStatus('Analyzing...');
  try {
    const text = $("inputText").value.trim();
    const form = new FormData();
    form.append('text', text);
    const data = await postFormData('/api/analyze', form);
    renderAnalysis(data);
    setStatus('Done.');
  } catch (e) {
    setStatus(e.message);
  }
});

$("btnSummarize").addEventListener("click", async () => {
  setStatus('Summarizing...');
  $("btnDownload").disabled = true;
  try {
    const form = new FormData();
    const file = $("pdfFile").files[0];
    const text = $("inputText").value.trim();
    if (file) form.append('file', file);
    if (text) form.append('text', text);
    form.append('summary_length', $("summaryLength").value);
    form.append('language', $("language").value);
    form.append('format', $("format").value);
    form.append('include_keywords', $("includeKeywords").checked);
    form.append('include_sentiment', $("includeSentiment").checked);
  form.append('model', $("model").value);
  const data = await postFormData('/api/summarize', form);
    renderSummary(data.summary);
    renderAnalysis(data.analysis);
    setStatus('Done.');
    $("btnDownload").disabled = false;
    $("btnDownload").onclick = () => downloadSummary(data);
  } catch (e) {
    setStatus(e.message);
  }
});

function downloadSummary(data) {
  const parts = [];
  parts.push('Abstractive Summary:\n');
  parts.push(data.summary.abstractive + '\n\n');
  parts.push('Key Points:\n');
  (data.summary.key_points || []).forEach(p => parts.push('- ' + p + '\n'));
  const blob = new Blob(parts, { type: 'text/plain;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'summary.txt';
  a.click();
  URL.revokeObjectURL(url);
}


