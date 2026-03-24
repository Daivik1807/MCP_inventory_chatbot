const form = document.getElementById('chat-form');
const input = document.getElementById('message');
const chat = document.getElementById('chat-window');
const userTpl = document.getElementById('msg-user');
const botTpl = document.getElementById('msg-bot');

function addUserMessage(text) {
  const node = userTpl.content.cloneNode(true);
  node.querySelector('.bubble').textContent = text;
  chat.appendChild(node);
  chat.scrollTop = chat.scrollHeight;
}

function addBotMessage(html) {
  const node = botTpl.content.cloneNode(true);
  node.querySelector('.bubble').innerHTML = html;
  chat.appendChild(node);
  chat.scrollTop = chat.scrollHeight;
}

function buildResultTable(rows) {
  if (!Array.isArray(rows) || rows.length === 0) return '';
  const cols = Object.keys(rows[0]);
  let html = '<table><thead><tr>' + cols.map(c => `<th>${c}</th>`).join('') + '</tr></thead><tbody>';
  rows.forEach(row => {
    html += '<tr>' + cols.map(c => `<td>${row[c] ?? ''}</td>`).join('') + '</tr>';
  });
  html += '</tbody></table>';
  return html;
}

form.addEventListener('htmx:beforeRequest', (e) => {
  const text = input.value.trim();
  if (!text) { e.preventDefault(); return; }
  addUserMessage(text);
});

form.addEventListener('htmx:afterOnLoad', (e) => {
  try {
    const data = JSON.parse(e.detail.xhr.responseText);

    if (!data.ok) {
      addBotMessage(`<b>Error:</b> ${data.error}`);
      return;
    }

    let html = '';

    // Primary: show Claude's natural language answer
    if (data.answer) {
      html += `<div class="answer">${data.answer}</div>`;
    }

    // Secondary: show data table or JSON if result is non-trivial
    const res = data.result;
    if (Array.isArray(res) && res.length) {
      html += buildResultTable(res);
    } else if (res && typeof res === 'object' && !res.error) {
      html += `<pre>${JSON.stringify(res, null, 2)}</pre>`;
    }

    // Footer: show which tool was called
    if (data.tool) {
      const argsStr = data.args && Object.keys(data.args).length
        ? ` &nbsp;<code>${JSON.stringify(data.args)}</code>` : '';
      html += `<div class="tool-badge">tool: <b>${data.tool}</b>${argsStr}</div>`;
    }

    addBotMessage(html || '<i>No response.</i>');
  } catch (err) {
    addBotMessage(`<b>Parse error:</b> ${err.message}`);
  } finally {
    input.value = '';
    input.focus();
  }
});

form.addEventListener('submit', (e) => {
  e.preventDefault();
});
