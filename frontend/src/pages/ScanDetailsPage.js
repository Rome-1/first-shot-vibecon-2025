import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { toast } from 'sonner';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Drawer, DrawerContent, DrawerHeader, DrawerTitle } from '../components/ui/drawer';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { ScrollArea } from '../components/ui/scroll-area';
import { Separator } from '../components/ui/separator';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table';
import { TransformWrapper, TransformComponent } from 'react-zoom-pan-pinch';
import { ArrowLeft, Download, XCircle, ZoomIn, ZoomOut, Maximize, AlertCircle, CheckCircle, Loader2, Play, Pause } from 'lucide-react';
import FlowsPanel from '../components/FlowsPanel';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';

export default function ScanDetailsPage() {
  const { scanId } = useParams();
  const navigate = useNavigate();
  const [scan, setScan] = useState(null);
  const [logs, setLogs] = useState([]);
  const [issues, setIssues] = useState([]);
  const [pages, setPages] = useState([]);
  const [selectedIssue, setSelectedIssue] = useState(null);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [categoryFilter, setCategoryFilter] = useState('all');
  const [severityFilter, setSeverityFilter] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');
  const logScrollRef = useRef(null);
  
  useEffect(() => {
    fetchScan();
    fetchIssues();
    fetchPages();
    connectSSE();
  }, [scanId]);
  
  useEffect(() => {
    fetchIssues();
  }, [categoryFilter, severityFilter, searchQuery]);
  
  const fetchScan = async () => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/scans/${scanId}`);
      const data = await response.json();
      setScan(data);
    } catch (error) {
      toast.error('Error fetching scan');
    }
  };
  
  const fetchIssues = async () => {
    try {
      let url = `${BACKEND_URL}/api/scans/${scanId}/issues?limit=100`;
      if (categoryFilter !== 'all') url += `&category=${categoryFilter}`;
      if (severityFilter !== 'all') url += `&severity=${severityFilter}`;
      if (searchQuery) url += `&q=${searchQuery}`;
      
      const response = await fetch(url);
      const data = await response.json();
      setIssues(data.issues || []);
    } catch (error) {
      console.error('Error fetching issues:', error);
    }
  };
  
  const fetchPages = async () => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/scans/${scanId}/pages?limit=50`);
      const data = await response.json();
      setPages(data.pages || []);
    } catch (error) {
      console.error('Error fetching pages:', error);
    }
  };
  
  const connectSSE = () => {
    const eventSource = new EventSource(`${BACKEND_URL}/api/scans/${scanId}/stream`);
    
    eventSource.addEventListener('progress', (e) => {
      const data = JSON.parse(e.data);
      addLog('info', data.msg);
    });
    
    eventSource.addEventListener('page', (e) => {
      const data = JSON.parse(e.data);
      addLog('info', `Visited: ${data.url}`);
      setPages(prev => [...prev, data]);
    });
    
    eventSource.addEventListener('issue', (e) => {
      const data = JSON.parse(e.data);
      addLog('warn', `Issue found: ${data.title}`);
      setIssues(prev => [...prev, data]);
    });
    
    eventSource.addEventListener('finished', (e) => {
      const data = JSON.parse(e.data);
      addLog('info', `Scan completed: ${data.stats.pages_visited} pages, ${data.stats.issues_found} issues`);
      fetchScan();
      eventSource.close();
    });
    
    eventSource.addEventListener('error', (e) => {
      if (e.data) {
        const data = JSON.parse(e.data);
        addLog('error', `Error: ${data.message}`);
      }
      fetchScan();
      eventSource.close();
    });
    
    return () => eventSource.close();
  };
  
  const addLog = (level, message) => {
    const timestamp = new Date().toLocaleTimeString();
    setLogs(prev => [...prev, { level, message, timestamp }]);
    setTimeout(() => {
      if (logScrollRef.current) {
        logScrollRef.current.scrollTop = logScrollRef.current.scrollHeight;
      }
    }, 0);
  };
  
  const handleCancelScan = async () => {
    try {
      await fetch(`${BACKEND_URL}/api/scans/${scanId}/cancel`, { method: 'POST' });
      toast.success('Scan canceled');
      fetchScan();
    } catch (error) {
      toast.error('Error canceling scan');
    }
  };
  
  const handleDownloadJSON = () => {
    window.open(`${BACKEND_URL}/api/scans/${scanId}/report.json`, '_blank');
  };
  
  const handleDownloadZIP = () => {
    window.open(`${BACKEND_URL}/api/scans/${scanId}/report.zip`, '_blank');
  };
  
  const openIssueDrawer = (issue) => {
    setSelectedIssue(issue);
    setDrawerOpen(true);
  };
  
  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'critical': return 'bg-[hsl(var(--severity-critical))] text-white';
      case 'high': return 'bg-[hsl(var(--severity-high))] text-white';
      case 'medium': return 'bg-[hsl(var(--severity-med))] text-white';
      case 'low': return 'bg-[hsl(var(--severity-low))] text-white';
      default: return 'bg-[hsl(var(--surface-2))] text-[hsl(var(--ink))]';
    }
  };
  
  const getStatusIcon = (status) => {
    switch (status) {
      case 'done': return <CheckCircle className="h-5 w-5 text-[hsl(var(--success))]" />;
      case 'running': return <Loader2 className="h-5 w-5 text-[hsl(var(--accent))] animate-spin" />;
      case 'error': return <XCircle className="h-5 w-5 text-[hsl(var(--danger))]" />;
      case 'canceled': return <XCircle className="h-5 w-5 text-[hsl(var(--ink-muted))]" />;
      default: return <AlertCircle className="h-5 w-5 text-[hsl(var(--ink-muted))]" />;
    }
  };
  
  if (!scan) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <Loader2 className="h-8 w-8 animate-spin text-[hsl(var(--primary))]" />
      </div>
    );
  }
  
  return (
    <div className="min-h-screen pb-8">
      {/* Header */}
      <div className="bg-[hsl(var(--bg-elevated))] border-b border-[hsl(var(--border))] sticky top-0 z-10">
        <div className="container mx-auto max-w-[1320px] px-4 md:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <Button
                variant="ghost"
                size="icon"
                onClick={() => navigate('/')}
                data-testid="back-button"
              >
                <ArrowLeft className="h-5 w-5" />
              </Button>
              <div>
                <div className="flex items-center gap-3">
                  {getStatusIcon(scan.status)}
                  <h1 className="text-xl md:text-2xl font-semibold tracking-tight">Scan Details</h1>
                </div>
                <p className="text-xs text-[hsl(var(--ink-muted))] font-mono mt-1">{scan.input.url}</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              {scan.status === 'running' && (
                <Button variant="outline" size="sm" onClick={handleCancelScan} data-testid="cancel-scan-button">
                  <XCircle className="h-4 w-4 mr-2" />
                  Cancel
                </Button>
              )}
              {scan.status === 'done' && (
                <>
                  <Button variant="outline" size="sm" onClick={handleDownloadJSON} data-testid="download-json-button">
                    <Download className="h-4 w-4 mr-2" />
                    JSON
                  </Button>
                  <Button variant="outline" size="sm" onClick={handleDownloadZIP} data-testid="download-zip-button">
                    <Download className="h-4 w-4 mr-2" />
                    ZIP
                  </Button>
                </>
              )}
            </div>
          </div>
          
          {/* Stats */}
          <div className="grid grid-cols-3 gap-4 mt-4">
            <Card>
              <CardContent className="pt-6">
                <div className="text-2xl font-semibold">{scan.stats?.pages_visited || 0}</div>
                <p className="text-xs text-[hsl(var(--ink-muted))]">Pages Visited</p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-6">
                <div className="text-2xl font-semibold">{scan.stats?.issues_found || 0}</div>
                <p className="text-xs text-[hsl(var(--ink-muted))]">Issues Found</p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-6">
                <div className="text-2xl font-semibold">{scan.stats?.duration_ms ? (scan.stats.duration_ms / 1000).toFixed(1) : '0.0'}s</div>
                <p className="text-xs text-[hsl(var(--ink-muted))]">Duration</p>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
      
      {/* Main Content */}
      <div className="container mx-auto max-w-[1320px] px-4 md:px-6 lg:px-8 mt-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Live Log */}
          <div className="lg:col-span-1">
            <Card>
              <CardHeader>
                <CardTitle className="text-base">Live Log</CardTitle>
              </CardHeader>
              <CardContent>
                <ScrollArea
                  ref={logScrollRef}
                  className="h-64 rounded border border-[hsl(var(--border))] bg-[hsl(var(--surface-1))] p-3"
                  data-testid="sse-log-panel"
                >
                  <div className="space-y-1 font-mono text-xs">
                    {logs.length === 0 && (
                      <p className="text-[hsl(var(--ink-muted))]">Waiting for events...</p>
                    )}
                    {logs.map((log, idx) => {
                      const color = log.level === 'error' ? 'text-[hsl(var(--log-error))]' :
                                   log.level === 'warn' ? 'text-[hsl(var(--log-warn))]' :
                                   'text-[hsl(var(--log-info))]';
                      return (
                        <div key={idx} className={color} data-testid="sse-log-line">
                          [{log.timestamp}] {log.message}
                        </div>
                      );
                    })}
                  </div>
                </ScrollArea>
              </CardContent>
            </Card>
          </div>
          
          {/* Issues Table */}
          <div className="lg:col-span-2">
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <CardTitle className="text-base">Issues</CardTitle>
                  <div className="flex items-center gap-2">
                    <Select value={categoryFilter} onValueChange={setCategoryFilter}>
                      <SelectTrigger className="w-[140px] h-8 text-xs" data-testid="category-filter">
                        <SelectValue placeholder="Category" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="all">All Categories</SelectItem>
                        <SelectItem value="http">HTTP</SelectItem>
                        <SelectItem value="console">Console</SelectItem>
                        <SelectItem value="resource">Resource</SelectItem>
                        <SelectItem value="js">JavaScript</SelectItem>
                        <SelectItem value="performance">Performance</SelectItem>
                      </SelectContent>
                    </Select>
                    
                    <Select value={severityFilter} onValueChange={setSeverityFilter}>
                      <SelectTrigger className="w-[140px] h-8 text-xs" data-testid="severity-filter">
                        <SelectValue placeholder="Severity" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="all">All Severities</SelectItem>
                        <SelectItem value="critical">Critical</SelectItem>
                        <SelectItem value="high">High</SelectItem>
                        <SelectItem value="medium">Medium</SelectItem>
                        <SelectItem value="low">Low</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>
                <Input
                  placeholder="Search issues..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="mt-2"
                  data-testid="search-input"
                />
              </CardHeader>
              <CardContent>
                {issues.length === 0 ? (
                  <div className="text-center py-12">
                    <CheckCircle className="h-12 w-12 text-[hsl(var(--success))] mx-auto mb-4" />
                    <p className="text-sm text-[hsl(var(--ink-muted))]">No issues found yet</p>
                  </div>
                ) : (
                  <div className="rounded-lg border border-[hsl(var(--border))]" data-testid="issues-table">
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead className="w-[100px]">Severity</TableHead>
                          <TableHead>Title</TableHead>
                          <TableHead className="w-[120px]">Category</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {issues.map((issue) => (
                          <TableRow
                            key={issue.id}
                            onClick={() => openIssueDrawer(issue)}
                            className="cursor-pointer hover:bg-[hsl(var(--surface-2))] transition-colors"
                            data-testid="issue-row"
                          >
                            <TableCell>
                              <Badge className={`${getSeverityColor(issue.severity)} text-xs`} data-testid="severity-badge">
                                {issue.severity}
                              </Badge>
                            </TableCell>
                            <TableCell className="font-medium">{issue.title}</TableCell>
                            <TableCell>
                              <Badge variant="outline" className="text-xs">{issue.category}</Badge>
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>
        </div>
        
        {/* FlowsPanel - shown only if agentic features were used */}
        {scan && <FlowsPanel scanId={scanId} stats={scan.stats} />}
      </div>
      
      {/* Issue Drawer */}
      <Drawer open={drawerOpen} onOpenChange={setDrawerOpen}>
        <DrawerContent className="max-h-[92vh]" data-testid="issue-drawer">
          <div className="mx-auto w-full max-w-[1400px] p-6">
            <DrawerHeader className="px-0">
              <DrawerTitle>{selectedIssue?.title}</DrawerTitle>
            </DrawerHeader>
            
            {selectedIssue && (
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-4">
                {/* Screenshot */}
                <div className="bg-[hsl(var(--surface-1))] rounded-lg border border-[hsl(var(--border))] overflow-hidden">
                  {selectedIssue.evidence?.screenshot_path ? (
                    <TransformWrapper initialScale={1}>
                      {({ zoomIn, zoomOut, resetTransform }) => (
                        <div className="relative">
                          <div className="absolute z-10 right-2 top-2 flex gap-2">
                            <Button size="sm" variant="secondary" onClick={() => zoomIn()} data-testid="zoom-in-button">
                              <ZoomIn className="h-4 w-4" />
                            </Button>
                            <Button size="sm" variant="secondary" onClick={() => zoomOut()} data-testid="zoom-out-button">
                              <ZoomOut className="h-4 w-4" />
                            </Button>
                            <Button size="sm" variant="secondary" onClick={() => resetTransform()} data-testid="fit-button">
                              <Maximize className="h-4 w-4" />
                            </Button>
                          </div>
                          <TransformComponent>
                            <img
                              src={`${BACKEND_URL}/api/scans/${scanId}/screenshots/${selectedIssue.evidence.screenshot_path.split('/').pop()}`}
                              alt="Issue screenshot"
                              className="w-full h-auto select-none"
                              data-testid="screenshot-image"
                              onError={(e) => {
                                e.target.src = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="400" height="300"%3E%3Crect fill="%23f0f0f0" width="400" height="300"/%3E%3Ctext x="50%25" y="50%25" text-anchor="middle" fill="%23999"%3EScreenshot not available%3C/text%3E%3C/svg%3E';
                              }}
                            />
                          </TransformComponent>
                        </div>
                      )}
                    </TransformWrapper>
                  ) : (
                    <div className="flex items-center justify-center h-64 text-[hsl(var(--ink-muted))]">
                      No screenshot available
                    </div>
                  )}
                </div>
                
                {/* Details */}
                <div>
                  <Tabs defaultValue="details">
                    <TabsList>
                      <TabsTrigger value="details">Details</TabsTrigger>
                      <TabsTrigger value="console" data-testid="tab-console">Console</TabsTrigger>
                      <TabsTrigger value="steps" data-testid="tab-steps">Repro Steps</TabsTrigger>
                    </TabsList>
                    
                    <TabsContent value="details" className="space-y-4 mt-4">
                      <div>
                        <p className="text-xs text-[hsl(var(--ink-muted))]">Description</p>
                        <p className="text-sm mt-1">{selectedIssue.description}</p>
                      </div>
                      <Separator />
                      <div>
                        <p className="text-xs text-[hsl(var(--ink-muted))]">Page URL</p>
                        <p className="text-sm font-mono mt-1 break-all">{selectedIssue.page_url}</p>
                      </div>
                      {selectedIssue.selector && (
                        <>
                          <Separator />
                          <div>
                            <p className="text-xs text-[hsl(var(--ink-muted))]">Selector</p>
                            <code className="text-sm font-mono mt-1 block">{selectedIssue.selector}</code>
                          </div>
                        </>
                      )}
                      {selectedIssue.evidence?.request_url && (
                        <>
                          <Separator />
                          <div>
                            <p className="text-xs text-[hsl(var(--ink-muted))]">Failed Resource</p>
                            <p className="text-sm font-mono mt-1 break-all">{selectedIssue.evidence.request_url}</p>
                          </div>
                        </>
                      )}
                    </TabsContent>
                    
                    <TabsContent value="console" className="mt-4">
                      {selectedIssue.evidence?.console_excerpt ? (
                        <ScrollArea className="h-64 rounded border border-[hsl(var(--border))] bg-[hsl(var(--surface-1))] p-3">
                          <pre className="font-mono text-xs text-[hsl(var(--log-error))]">{selectedIssue.evidence.console_excerpt}</pre>
                        </ScrollArea>
                      ) : (
                        <p className="text-sm text-[hsl(var(--ink-muted))]">No console data available</p>
                      )}
                    </TabsContent>
                    
                    <TabsContent value="steps" className="mt-4">
                      {selectedIssue.repro_steps && selectedIssue.repro_steps.length > 0 ? (
                        <ol className="list-decimal pl-6 space-y-2">
                          {selectedIssue.repro_steps.map((step, idx) => (
                            <li key={idx} className="text-sm">{step}</li>
                          ))}
                        </ol>
                      ) : (
                        <p className="text-sm text-[hsl(var(--ink-muted))]">No reproduction steps available</p>
                      )}
                    </TabsContent>
                  </Tabs>
                </div>
              </div>
            )}
          </div>
        </DrawerContent>
      </Drawer>
    </div>
  );
}
