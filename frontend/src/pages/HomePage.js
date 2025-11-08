import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { toast } from 'sonner';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Switch } from '../components/ui/switch';
import { Label } from '../components/ui/label';
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from '../components/ui/accordion';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table';
import { Badge } from '../components/ui/badge';
import { PlayCircle, Loader2 } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';

export default function HomePage() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [recentScans, setRecentScans] = useState([]);
  
  // Form state
  const [url, setUrl] = useState(localStorage.getItem('bugscout_last_url') || '');
  const [maxDepth, setMaxDepth] = useState(localStorage.getItem('bugscout_max_depth') || '2');
  const [maxPages, setMaxPages] = useState(localStorage.getItem('bugscout_max_pages') || '30');
  const [device, setDevice] = useState(localStorage.getItem('bugscout_device') || 'desktop');
  const [sameOrigin, setSameOrigin] = useState(localStorage.getItem('bugscout_same_origin') !== 'false');
  const [respectRobots, setRespectRobots] = useState(localStorage.getItem('bugscout_respect_robots') !== 'false');
  const [watchMode, setWatchMode] = useState(false);
  const [maxRuntime, setMaxRuntime] = useState(localStorage.getItem('bugscout_max_runtime') || '180');
  
  useEffect(() => {
    fetchRecentScans();
  }, []);
  
  const fetchRecentScans = async () => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/scans?limit=10`);
      const data = await response.json();
      setRecentScans(data.scans || []);
    } catch (error) {
      console.error('Error fetching recent scans:', error);
    }
  };
  
  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!url) {
      toast.error('Please enter a URL');
      return;
    }
    
    // Save preferences
    localStorage.setItem('bugscout_last_url', url);
    localStorage.setItem('bugscout_max_depth', maxDepth);
    localStorage.setItem('bugscout_max_pages', maxPages);
    localStorage.setItem('bugscout_device', device);
    localStorage.setItem('bugscout_same_origin', sameOrigin);
    localStorage.setItem('bugscout_respect_robots', respectRobots);
    localStorage.setItem('bugscout_max_runtime', maxRuntime);
    
    setLoading(true);
    
    try {
      const response = await fetch(`${BACKEND_URL}/api/scans`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          url,
          max_depth: parseInt(maxDepth),
          max_pages: parseInt(maxPages),
          device,
          same_origin_only: sameOrigin,
          respect_robots: respectRobots,
          watch_mode: watchMode,
          max_runtime_sec: parseInt(maxRuntime),
        }),
      });
      
      if (!response.ok) {
        throw new Error('Failed to start scan');
      }
      
      const data = await response.json();
      toast.success('Scan started!', { description: `Scan ID: ${data.scan_id.slice(0, 8)}...` });
      navigate(`/scan/${data.scan_id}`);
    } catch (error) {
      toast.error('Error', { description: error.message });
      setLoading(false);
    }
  };
  
  const getStatusColor = (status) => {
    switch (status) {
      case 'done': return 'bg-[hsl(var(--success))] text-[hsl(var(--success-ink))]';
      case 'running': return 'bg-[hsl(var(--accent))] text-[hsl(var(--accent-ink))]';
      case 'error': return 'bg-[hsl(var(--danger))] text-[hsl(var(--danger-ink))]';
      case 'canceled': return 'bg-[hsl(var(--ink-muted))] text-white';
      default: return 'bg-[hsl(var(--surface-2))] text-[hsl(var(--ink))]';
    }
  };
  
  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <div className="relative overflow-hidden bg-gradient-to-br from-[hsl(188_85%_96%)] via-[hsl(201_91%_95%)] to-[hsl(188_85%_96%)] dark:from-[hsl(215_8%_12%)] dark:to-[hsl(200_12%_10%)]">
        <div className="absolute inset-0 opacity-[0.03] bg-[url('data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjAiIGhlaWdodD0iNjAiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+PGRlZnM+PHBhdHRlcm4gaWQ9ImdyaWQiIHdpZHRoPSI2MCIgaGVpZ2h0PSI2MCIgcGF0dGVyblVuaXRzPSJ1c2VyU3BhY2VPblVzZSI+PHBhdGggZD0iTSAxMCAwIEwgMCAwIDAgMTAiIGZpbGw9Im5vbmUiIHN0cm9rZT0iYmxhY2siIHN0cm9rZS13aWR0aD0iMSIvPjwvcGF0dGVybj48L2RlZnM+PHJlY3Qgd2lkdGg9IjEwMCUiIGhlaWdodD0iMTAwJSIgZmlsbD0idXJsKCNncmlkKSIvPjwvc3ZnPg==')]" />
        <div className="container mx-auto max-w-[1320px] px-4 md:px-6 lg:px-8 py-12 md:py-20 relative z-10">
          <div className="text-center mb-8">
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-semibold tracking-tight mb-4">
              BugScout
            </h1>
            <p className="text-sm md:text-base text-[hsl(var(--ink-muted))] max-w-2xl mx-auto">
              AI-powered website explorer that finds bugs with evidence. Launch an autonomous browser agent to discover issues, capture screenshots, and generate actionable reports.
            </p>
          </div>
        </div>
      </div>
      
      {/* Main Content */}
      <div className="container mx-auto max-w-[1320px] px-4 md:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Scan Form */}
          <div className="lg:col-span-2">
            <Card data-testid="scan-form-card">
              <CardHeader>
                <CardTitle>New Scan</CardTitle>
                <CardDescription>Configure and start a new website scan</CardDescription>
              </CardHeader>
              <CardContent>
                <form onSubmit={handleSubmit} className="space-y-6">
                  <div className="space-y-2">
                    <Label htmlFor="url">Target URL *</Label>
                    <Input
                      id="url"
                      data-testid="scan-url-input"
                      type="url"
                      placeholder="https://example.com"
                      value={url}
                      onChange={(e) => setUrl(e.target.value)}
                      required
                    />
                  </div>
                  
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div className="space-y-2">
                      <Label htmlFor="maxDepth">Max Depth</Label>
                      <Input
                        id="maxDepth"
                        data-testid="crawl-depth-input"
                        type="number"
                        min="1"
                        max="5"
                        value={maxDepth}
                        onChange={(e) => setMaxDepth(e.target.value)}
                      />
                    </div>
                    
                    <div className="space-y-2">
                      <Label htmlFor="maxPages">Max Pages</Label>
                      <Input
                        id="maxPages"
                        data-testid="max-pages-input"
                        type="number"
                        min="1"
                        max="100"
                        value={maxPages}
                        onChange={(e) => setMaxPages(e.target.value)}
                      />
                    </div>
                    
                    <div className="space-y-2">
                      <Label htmlFor="maxRuntime">Max Runtime (sec)</Label>
                      <Input
                        id="maxRuntime"
                        data-testid="max-runtime-input"
                        type="number"
                        min="60"
                        max="600"
                        value={maxRuntime}
                        onChange={(e) => setMaxRuntime(e.target.value)}
                      />
                    </div>
                  </div>
                  
                  <div className="space-y-2">
                    <Label htmlFor="device">Device</Label>
                    <Select value={device} onValueChange={setDevice}>
                      <SelectTrigger id="device" data-testid="device-select">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="desktop">Desktop (1366x768)</SelectItem>
                        <SelectItem value="mobile">Mobile (iPhone 12)</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <div className="space-y-0.5">
                        <Label htmlFor="same-origin">Same-origin only</Label>
                        <p className="text-xs text-[hsl(var(--ink-muted))]">Only follow links on the same domain</p>
                      </div>
                      <Switch
                        id="same-origin"
                        data-testid="same-origin-switch"
                        checked={sameOrigin}
                        onCheckedChange={setSameOrigin}
                      />
                    </div>
                    
                    <div className="flex items-center justify-between">
                      <div className="space-y-0.5">
                        <Label htmlFor="respect-robots">Respect robots.txt</Label>
                        <p className="text-xs text-[hsl(var(--ink-muted))]">Follow robots.txt rules</p>
                      </div>
                      <Switch
                        id="respect-robots"
                        data-testid="respect-robots-switch"
                        checked={respectRobots}
                        onCheckedChange={setRespectRobots}
                      />
                    </div>
                    
                    <div className="flex items-center justify-between">
                      <div className="space-y-0.5">
                        <Label htmlFor="watch-mode">Watch Mode</Label>
                        <p className="text-xs text-[hsl(var(--ink-muted))]">Show browser window (headed mode)</p>
                      </div>
                      <Switch
                        id="watch-mode"
                        data-testid="watch-mode-switch"
                        checked={watchMode}
                        onCheckedChange={setWatchMode}
                      />
                    </div>
                  </div>
                  
                  <Accordion type="single" collapsible data-testid="auth-accordion">
                    <AccordionItem value="auth">
                      <AccordionTrigger>Authentication (Optional)</AccordionTrigger>
                      <AccordionContent className="space-y-4 pt-4">
                        <Input placeholder="Login URL" />
                        <Input placeholder="Username" />
                        <Input type="password" placeholder="Password" />
                      </AccordionContent>
                    </AccordionItem>
                  </Accordion>
                  
                  <div className="flex justify-end">
                    <Button
                      type="submit"
                      data-testid="start-scan-button"
                      disabled={loading}
                      className="bg-[hsl(var(--primary))] text-[hsl(var(--primary-ink))] hover:bg-[hsl(var(--primary))]/90 transition-colors"
                    >
                      {loading ? (
                        <>
                          <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                          Starting...
                        </>
                      ) : (
                        <>
                          <PlayCircle className="mr-2 h-4 w-4" />
                          Start Scan
                        </>
                      )}
                    </Button>
                  </div>
                </form>
              </CardContent>
            </Card>
          </div>
          
          {/* Recent Scans */}
          <div className="lg:col-span-1">
            <Card>
              <CardHeader>
                <CardTitle>Recent Scans</CardTitle>
                <CardDescription>Your latest scan history</CardDescription>
              </CardHeader>
              <CardContent>
                {recentScans.length === 0 ? (
                  <p className="text-sm text-[hsl(var(--ink-muted))] text-center py-8">No scans yet</p>
                ) : (
                  <div className="space-y-3">
                    {recentScans.map((scan) => (
                      <div
                        key={scan.id}
                        onClick={() => navigate(`/scan/${scan.id}`)}
                        className="p-3 rounded-lg border border-[hsl(var(--border))] hover:bg-[hsl(var(--surface-2))] cursor-pointer transition-colors"
                      >
                        <div className="flex items-start justify-between mb-2">
                          <p className="text-xs font-mono text-[hsl(var(--ink-muted))] truncate flex-1">
                            {scan.input.url}
                          </p>
                          <Badge className={`ml-2 text-xs ${getStatusColor(scan.status)}`}>
                            {scan.status}
                          </Badge>
                        </div>
                        <div className="flex items-center gap-4 text-xs text-[hsl(var(--ink-muted))]">
                          <span>{scan.stats.pages_visited} pages</span>
                          <span>{scan.stats.issues_found} issues</span>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
            
            {/* Test Site Card */}
            <Card className="mt-4">
              <CardHeader>
                <CardTitle className="text-base">Try Test Site</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-xs text-[hsl(var(--ink-muted))] mb-3">
                  Test BugScout with our demo site containing intentional bugs.
                </p>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => {
                    const testUrl = window.location.origin + '/api/testsite';
                    setUrl(testUrl);
                  }}
                  className="w-full"
                >
                  Load Test Site URL
                </Button>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
}
