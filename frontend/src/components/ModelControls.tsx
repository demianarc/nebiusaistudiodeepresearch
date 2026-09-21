'use client';

import { useCallback, useEffect, useState } from 'react';
import { getBackendUrl } from '@/config';

export interface ResearchSettings {
  model: string;
  temperature: number | null;
  max_tokens: number;
}

interface ModelOption {
  id: string;
  name: string;
  context_length: number | null;
  sampling_parameters: string[];
}

interface ModelCatalog {
  models: ModelOption[];
  default_model: string;
  default_temperature: number;
  default_max_tokens: number;
}

interface ModelControlsProps {
  value: ResearchSettings | null;
  onChange: (settings: ResearchSettings) => void;
  disabled: boolean;
}

const tokenLimits = [1024, 2048, 4096, 8192, 16384, 32768];
const inputStyle = 'demo-input';

export default function ModelControls({ value, onChange, disabled }: ModelControlsProps) {
  const [catalog, setCatalog] = useState<ModelCatalog | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadModels = useCallback(async (signal?: AbortSignal) => {
    setLoading(true);
    setError('');
    try {
      const response = await fetch(`${getBackendUrl()}/api/models`, { signal });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || 'Unable to load models.');
      if (!Array.isArray(data.models) || !data.models.length) {
        throw new Error('No chat models are available for this Nebius key.');
      }
      const result = data as ModelCatalog;
      setCatalog(result);
      const initial = result.models.find(model => model.id === result.default_model) || result.models[0];
      onChange({ model: initial.id, max_tokens: result.default_max_tokens,
        temperature: initial.sampling_parameters.includes('temperature') ? result.default_temperature : null });
    } catch (cause) {
      if (signal?.aborted) return;
      setError(cause instanceof Error ? cause.message : 'Unable to load models.');
    } finally {
      if (!signal?.aborted) setLoading(false);
    }
  }, [onChange]);

  useEffect(() => {
    const controller = new AbortController();
    void loadModels(controller.signal);
    return () => controller.abort();
  }, [loadModels]);

  const selected = catalog?.models.find(model => model.id === value?.model);
  const supportsTemperature = selected?.sampling_parameters.includes('temperature');

  return (
    <section className="settings-card space-y-4" aria-label="Model settings" aria-busy={loading}>
      <div className="panel-heading"><div><p className="eyebrow">01 / INFERENCE</p></div>{catalog && <span className="count-badge">{catalog.models.length} models</span>}</div>
      {loading && <p role="status" className="text-sm text-muted">Loading models from Nebius…</p>}
      {error && <div role="alert" className="space-y-2 text-sm text-red-700">
        <p>{error}</p>
        <button type="button" className="underline" disabled={disabled || loading} onClick={() => void loadModels()}>Retry loading models</button>
      </div>}
      {catalog && value && <>
        <label htmlFor="research-model" className="field-label">Model</label>
        <select id="research-model" className={inputStyle} value={value.model} disabled={disabled || loading}
          onChange={event => {
            const model = catalog.models.find(candidate => candidate.id === event.target.value)!;
            onChange({ ...value, model: model.id,
              temperature: model.sampling_parameters.includes('temperature') ? value.temperature ?? catalog.default_temperature : null,
              max_tokens: model.context_length && value.max_tokens >= model.context_length ? 4096 : value.max_tokens });
          }}>
          {catalog.models.map(model => <option key={model.id} value={model.id}>{model.name} · {model.id.split('/')[0]}</option>)}
        </select>
        <div className="flex flex-wrap justify-between gap-1 text-xs text-muted">
          <span className="break-all">{value.model}</span>
          {selected?.context_length && <span>{selected.context_length.toLocaleString()} token context</span>}
        </div>
        <div className="text-sm">
          <fieldset disabled={disabled || loading} className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div className="space-y-1">
              <label htmlFor="temperature" className="block font-medium">Temperature</label>
              <select id="temperature" className={inputStyle} value={value.temperature ?? 'default'} disabled={!supportsTemperature || disabled || loading}
                onChange={event => onChange({ ...value, temperature: Number(event.target.value) })}>
                {!supportsTemperature && <option value="default">Provider default</option>}
                {supportsTemperature && [0, 0.2, 0.5, 0.7, 1, 1.5, 2].map(temperature => <option key={temperature} value={temperature}>{temperature}</option>)}
              </select>
              <p className="text-xs text-muted">{supportsTemperature ? 'Lower values make answers more consistent.' : 'Nebius does not list temperature control for this model.'}</p>
            </div>
            <div className="space-y-1">
              <label htmlFor="max-tokens" className="block font-medium">Max output tokens</label>
              <select id="max-tokens" className={inputStyle} value={value.max_tokens}
                onChange={event => onChange({ ...value, max_tokens: Number(event.target.value) })}>
                {tokenLimits.map(limit => <option key={limit} value={limit} disabled={!!selected?.context_length && limit >= selected.context_length}>{limit.toLocaleString()}</option>)}
              </select>
              <p className="text-xs text-muted">Per model call. Higher limits can increase time and cost.</p>
            </div>
          </fieldset>
        </div>
      </>}
    </section>
  );
}
