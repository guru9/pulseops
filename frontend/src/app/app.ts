import { Component, computed, OnDestroy, OnInit, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

interface Rule {
  id: string;
  name: string;
  rule_type: 'THRESHOLD' | 'EVENT_TYPE' | 'HEARTBEAT';
  severity: string;
  enabled: boolean;
  condition: Record<string, unknown>;
}

interface Incident {
  id: string;
  device_id: string;
  rule_id: string;
  status: 'OPEN' | 'ACKNOWLEDGED' | 'RESOLVED';
  severity: string;
  summary: string;
  occurrence_count: number;
  notification_status: string;
  last_triggered_at: string;
}

interface Device {
  device_id: string;
  status: string;
  last_seen_at: string;
}

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './app.html',
  styleUrl: './app.css',
})
export class App implements OnInit, OnDestroy {
  private readonly apiBase = 'http://127.0.0.1:8000/api/v1';
  private pollTimer: ReturnType<typeof setInterval> | null = null;

  readonly connected = signal(true);
  readonly loading = signal(false);
  readonly rules = signal<Rule[]>([]);
  readonly incidents = signal<Incident[]>([]);
  readonly devices = signal<Device[]>([]);
  readonly newRuleName = signal('High Temperature Alert');
  readonly newRuleThreshold = signal(80);
  readonly newRuleSeverity = signal<'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL'>('HIGH');

  readonly openIncidentsCount = computed(
    () => this.incidents().filter((i) => i.status === 'OPEN').length
  );
  readonly activeRulesCount = computed(
    () => this.rules().filter((r) => r.enabled).length
  );

  ngOnInit(): void {
    this.refreshAll();
    this.pollTimer = setInterval(() => this.refreshAll(), 3000);
  }

  ngOnDestroy(): void {
    if (this.pollTimer) clearInterval(this.pollTimer);
  }

  async refreshAll(): Promise<void> {
    this.loading.set(true);
    try {
      const [rulesRes, incRes, devRes] = await Promise.all([
        fetch(`${this.apiBase}/rules`),
        fetch(`${this.apiBase}/incidents`),
        fetch(`${this.apiBase}/devices`),
      ]);
      if (rulesRes.ok) this.rules.set(await rulesRes.json());
      if (incRes.ok) this.incidents.set(await incRes.json());
      if (devRes.ok) this.devices.set(await devRes.json());
      this.connected.set(true);
    } catch {
      this.connected.set(false);
    } finally {
      this.loading.set(false);
    }
  }

  async createThresholdRule(): Promise<void> {
    const res = await fetch(`${this.apiBase}/rules`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: this.newRuleName(),
        rule_type: 'THRESHOLD',
        condition: { field: 'temperature', op: '>', value: this.newRuleThreshold() },
        severity: this.newRuleSeverity(),
      }),
    });
    if (res.ok) {
      await this.refreshAll();
    }
  }

  async updateIncident(id: string, status: 'ACKNOWLEDGED' | 'RESOLVED'): Promise<void> {
    const res = await fetch(`${this.apiBase}/incidents/${id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status }),
    });
    if (res.ok) {
      await this.refreshAll();
    }
  }
}
