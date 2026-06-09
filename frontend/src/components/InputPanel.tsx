import { useState } from 'react';
import type { ScenarioTemplate } from '../types';

interface Props {
  templates: ScenarioTemplate[];
  onSubmit: (input: string) => void;
  loading: boolean;
}

export default function InputPanel({ templates, onSubmit, loading }: Props) {
  const [input, setInput] = useState('');
  const [selectedTemplate, setSelectedTemplate] = useState<ScenarioTemplate | null>(null);

  const handleSubmit = () => {
    if (input.trim() && !loading) {
      onSubmit(input.trim());
    }
  };

  const handleTemplateSelect = (tpl: ScenarioTemplate) => {
    setSelectedTemplate(tpl);
    setInput(tpl.input_example);
  };

  return (
    <div className="input-panel">
      <h3>应急意图输入</h3>

      <div className="template-list">
        {templates.map((tpl) => (
          <button
            key={tpl.title}
            className={`template-btn ${selectedTemplate?.title === tpl.title ? 'active' : ''}`}
            onClick={() => handleTemplateSelect(tpl)}
          >
            <div className="tpl-title">{tpl.title}</div>
            <div className="tpl-desc">{tpl.description}</div>
          </button>
        ))}
      </div>

      <div className="input-area">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="输入应急指令，例如：东区图书馆三楼疑似火情，保障监控回传和广播通知..."
          rows={4}
          disabled={loading}
        />
        <button
          className="submit-btn"
          onClick={handleSubmit}
          disabled={loading || !input.trim()}
        >
          {loading ? '处理中...' : '🚀 执行应急预案'}
        </button>
      </div>

      {selectedTemplate && (
        <div className="selected-info">
          <span className="event-type-badge">{selectedTemplate.event_type}</span>
          <span className={`risk-badge ${selectedTemplate.risk_level}`}>
            {selectedTemplate.risk_level}
          </span>
        </div>
      )}
    </div>
  );
}