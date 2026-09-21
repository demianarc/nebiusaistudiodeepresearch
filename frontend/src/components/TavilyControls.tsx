'use client';

export interface TavilySettings {
  search_depth: 'basic' | 'advanced';
  max_results: number;
  time_range: 'day' | 'week' | 'month' | 'year' | null;
  include_domains: string[];
  exclude_domains: string[];
}

export const defaultTavilySettings: TavilySettings = {
  search_depth: 'basic', max_results: 5, time_range: null,
  include_domains: [], exclude_domains: [],
};

interface Props {
  value: TavilySettings;
  onChange: (settings: TavilySettings) => void;
  disabled: boolean;
}

export default function TavilyControls({ value, onChange, disabled }: Props) {
  return (
    <section className="settings-card search-settings" aria-label="Tavily search settings">
      <div className="panel-heading"><div><p className="eyebrow">02 / WEB SEARCH</p></div></div>
      <fieldset disabled={disabled} className="mt-6 space-y-5">
        <div>
          <label htmlFor="search-depth" className="field-label">search_depth</label>
          <select id="search-depth" className="demo-input" value={value.search_depth}
            onChange={event => onChange({ ...value, search_depth: event.target.value as TavilySettings['search_depth'] })}>
            <option value="basic">basic</option><option value="advanced">advanced</option>
          </select>
        </div>
        <div className="grid grid-cols-2 gap-3">
          <div><label htmlFor="max-results" className="field-label">max_results</label>
            <select id="max-results" className="demo-input" value={value.max_results} onChange={event => onChange({ ...value, max_results: Number(event.target.value) })}>
              {[3, 5, 10, 15, 20].map(count => <option key={count} value={count}>{count}</option>)}
            </select>
          </div>
          <div><label htmlFor="time-range" className="field-label">time_range</label>
            <select id="time-range" className="demo-input" value={value.time_range ?? ''} onChange={event => onChange({ ...value, time_range: event.target.value as TavilySettings['time_range'] || null })}>
              <option value="">null</option><option value="day">day</option><option value="week">week</option><option value="month">month</option><option value="year">year</option>
            </select>
          </div>
        </div>
        <div className="domain-field">
          <label htmlFor="include-domains" className="field-label">include_domains</label>
          <input id="include-domains" className="demo-input" placeholder="nebius.com, tavily.com" autoCapitalize="none" spellCheck={false}
            onChange={event => onChange({ ...value, include_domains: event.target.value.split(/[,\s]+/).filter(Boolean) })} />
        </div>
        <div>
          <label htmlFor="exclude-domains" className="field-label">exclude_domains</label>
          <input id="exclude-domains" className="demo-input" placeholder="reddit.com, pinterest.com" autoCapitalize="none" spellCheck={false}
            onChange={event => onChange({ ...value, exclude_domains: event.target.value.split(/[,\s]+/).filter(Boolean) })} />
        </div>
      </fieldset>
    </section>
  );
}
