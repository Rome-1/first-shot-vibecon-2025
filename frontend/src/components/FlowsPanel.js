import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { ScrollArea } from '@/components/ui/scroll-area';
import { ArrowRight, CheckCircle, XCircle } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || '';

export default function FlowsPanel({ scanId, stats }) {
  const [flows, setFlows] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchFlows();
  }, [scanId]);

  const fetchFlows = async () => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/scans/${scanId}/flows`);
      const data = await response.json();
      setFlows(data.edges || []);
    } catch (error) {
      console.error('Failed to fetch flows:', error);
    } finally {
      setLoading(false);
    }
  };

  // Don't render if no agentic activity
  if (!stats || (stats.states_discovered === 0 && stats.actions_executed === 0)) {
    return null;
  }

  return (
    <Card data-testid="flows-panel" className="mt-4">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <span className="text-lg">🤖 Agentic Flows</span>
          <Badge variant="secondary" className="ml-2">
            {stats.flows_attempted || 0} attempted
          </Badge>
          <Badge variant="secondary">
            {stats.flows_completed || 0} completed
          </Badge>
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-4 gap-4 mb-4">
          <div className="text-center p-3 bg-surface-elevated rounded-lg">
            <div className="text-2xl font-semibold text-primary">
              {stats.states_discovered || 0}
            </div>
            <div className="text-xs text-muted-foreground mt-1">States Discovered</div>
          </div>
          <div className="text-center p-3 bg-surface-elevated rounded-lg">
            <div className="text-2xl font-semibold text-primary">
              {stats.actions_executed || 0}
            </div>
            <div className="text-xs text-muted-foreground mt-1">Actions Executed</div>
          </div>
          <div className="text-center p-3 bg-surface-elevated rounded-lg">
            <div className="text-2xl font-semibold text-primary">
              {stats.flows_attempted || 0}
            </div>
            <div className="text-xs text-muted-foreground mt-1">Flows Attempted</div>
          </div>
          <div className="text-center p-3 bg-surface-elevated rounded-lg">
            <div className="text-2xl font-semibold text-accent">
              {stats.flows_completed || 0}
            </div>
            <div className="text-xs text-muted-foreground mt-1">Flows Completed</div>
          </div>
        </div>

        {loading ? (
          <div className="text-center text-muted-foreground py-8">Loading flows...</div>
        ) : flows.length === 0 ? (
          <div className="text-center text-muted-foreground py-8">
            No flow transitions recorded yet.
          </div>
        ) : (
          <div>
            <h4 className="text-sm font-semibold mb-3 text-muted-foreground">
              Flow Timeline ({flows.length} transitions)
            </h4>
            <ScrollArea className="h-[300px] pr-4">
              <div className="space-y-2">
                {flows.map((flow, index) => (
                  <div
                    key={index}
                    data-testid="flow-edge"
                    className="flex items-center gap-3 p-3 rounded-lg bg-surface-soft hover:bg-surface-elevated transition-colors"
                  >
                    <div className="flex-shrink-0">
                      {flow.success ? (
                        <CheckCircle className="w-5 h-5 text-success" />
                      ) : (
                        <XCircle className="w-5 h-5 text-danger" />
                      )}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 text-sm">
                        <span className="font-mono text-xs text-muted-foreground">
                          {flow.from_state.substring(0, 8)}
                        </span>
                        <ArrowRight className="w-4 h-4 text-muted-foreground" />
                        <span className="font-mono text-xs text-muted-foreground">
                          {flow.to_state.substring(0, 8)}
                        </span>
                      </div>
                      <div className="text-sm font-medium mt-1 truncate">
                        {flow.action_label || flow.action_type || 'Unknown action'}
                      </div>
                      <div className="text-xs text-muted-foreground mt-1">
                        {new Date(flow.timestamp).toLocaleTimeString()}
                      </div>
                    </div>
                    <div className="flex-shrink-0">
                      <Badge variant={flow.success ? "default" : "destructive"} className="text-xs">
                        {flow.action_type}
                      </Badge>
                    </div>
                  </div>
                ))}
              </div>
            </ScrollArea>
          </div>
        )}

        <div className="mt-4 p-3 bg-surface-sunken rounded-lg text-xs text-muted-foreground">
          <strong>Note:</strong> Agentic mode uses AI-powered exploration to discover states,
          execute actions, and detect issues like no-ops, state desync, and stale renders.
        </div>
      </CardContent>
    </Card>
  );
}
