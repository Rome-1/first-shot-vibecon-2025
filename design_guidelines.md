{
  "product": {
    "name": "BugScout",
    "tagline": "AI-powered website explorer that finds bugs with evidence",
    "brand_attributes": ["technical", "precise", "trustworthy", "calm", "performant"],
    "audience": ["QA engineers", "frontend devs", "SREs", "product engineers"],
    "success_actions": [
      "Run a scan from Home Page",
      "Monitor live logs and triage issues on Scan Details",
      "Open Issue Drawer to review screenshots and repro steps",
      "Export report or create ticket via integrations (future)"
    ]
  },

  "semantic_colors": {
    "description": "Override or extend Tailwind CSS variables in :root and .dark. Keep strong contrast for developer-tool clarity.",
    "tokens_css_custom_properties": {
      ":root": {
        "--bg-soft": "210 22% 98%",
        "--bg-elevated": "0 0% 100%",
        "--bg-sunken": "210 16% 96%",
        "--ink": "222 47% 11%",
        "--ink-muted": "215 16% 40%",
        "--primary": "188 85% 38%",
        "--primary-ink": "0 0% 100%",
        "--accent": "201 91% 44%",
        "--accent-ink": "0 0% 100%",
        "--warning": "37 95% 55%",
        "--warning-ink": "222 47% 11%",
        "--danger": "0 82% 55%",
        "--danger-ink": "0 0% 100%",
        "--success": "162 72% 35%",
        "--success-ink": "0 0% 100%",
        "--border": "214 17% 90%",
        "--ring": "188 85% 38%",
        "--focus": "201 100% 36%",
        "--shadow": "222 47% 11% / 0.08",
        "--surface-1": "0 0% 100%",
        "--surface-2": "210 16% 96%",
        "--surface-3": "210 14% 93%",
        "--log-info": "215 16% 40%",
        "--log-warn": "37 95% 45%",
        "--log-error": "0 82% 50%",
        "--severity-low": "162 72% 30%",
        "--severity-med": "201 91% 35%",
        "--severity-high": "37 95% 45%",
        "--severity-critical": "0 82% 45%",
        "--g-hero": "linear-gradient(135deg, hsl(188 85% 96%) 0%, hsl(201 91% 95%) 60%, hsl(188 85% 96%) 100%)"
      },
      ".dark": {
        "--bg-soft": "220 8% 7%",
        "--bg-elevated": "215 9% 12%",
        "--bg-sunken": "220 7% 6%",
        "--ink": "0 0% 98%",
        "--ink-muted": "215 16% 72%",
        "--primary": "188 85% 45%",
        "--primary-ink": "222 67% 2%",
        "--accent": "201 91% 50%",
        "--accent-ink": "222 67% 2%",
        "--warning": "37 95% 58%",
        "--warning-ink": "222 67% 2%",
        "--danger": "0 82% 58%",
        "--danger-ink": "0 0% 98%",
        "--success": "162 72% 40%",
        "--success-ink": "0 0% 98%",
        "--border": "215 12% 18%",
        "--ring": "188 85% 45%",
        "--focus": "201 100% 60%",
        "--shadow": "0 0% 0% / 0.35",
        "--surface-1": "220 8% 7%",
        "--surface-2": "220 8% 10%",
        "--surface-3": "220 8% 12%",
        "--log-info": "215 16% 72%",
        "--log-warn": "37 95% 58%",
        "--log-error": "0 82% 62%",
        "--severity-low": "162 72% 50%",
        "--severity-med": "201 91% 60%",
        "--severity-high": "37 95% 58%",
        "--severity-critical": "0 82% 62%",
        "--g-hero": "linear-gradient(135deg, hsl(215 8% 12%) 0%, hsl(200 12% 10%) 100%)"
      }
    },
    "tailwind_mapping": {
      "background": "var(--bg-soft)",
      "foreground": "var(--ink)",
      "primary": "var(--primary)",
      "accent": "var(--accent)",
      "muted": "var(--bg-sunken)",
      "border": "var(--border)",
      "ring": "var(--ring)"
    }
  },

  "typography": {
    "fonts": {
      "heading": "Space Grotesk, ui-sans-serif, system-ui",
      "body": "Karla, Inter, ui-sans-serif, system-ui",
      "mono": "Source Code Pro, ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace"
    },
    "scales": {
      "h1": "text-4xl sm:text-5xl lg:text-6xl tracking-tight font-semibold",
      "h2": "text-base md:text-lg font-semibold tracking-tight",
      "body": "text-sm md:text-base",
      "small": "text-xs"
    },
    "usage": [
      "Headings use Space Grotesk with tight tracking for a utilitarian dev-tool feel.",
      "Logs, code, and network payloads must use the mono font.",
      "Avoid center-aligning paragraph content. Left-align tables and logs."
    ]
  },

  "layout_grid": {
    "container": "mx-auto max-w-[1320px] px-4 md:px-6 lg:px-8",
    "grid_usage": [
      "Home: single-column form on mobile, two-column (form | recent scans) on ≥md",
      "Scan Details: three-region layout — header toolbar, main (issues table), footer-timeline; use Drawer for screenshot",
      "Issue Drawer: 2-column in drawer (media | details), stack on mobile"
    ],
    "breakpoints": {
      "sm": "640px",
      "md": "768px",
      "lg": "1024px",
      "xl": "1280px"
    }
  },

  "buttons": {
    "radius": "0.5rem",
    "variants": {
      "primary": "bg-[hsl(var(--primary))] text-[hsl(var(--primary-ink))] hover:bg-[hsl(var(--primary))]/90 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[hsl(var(--focus))] disabled:opacity-60 disabled:cursor-not-allowed transition-colors",
      "secondary": "bg-[hsl(var(--surface-2))] text-[hsl(var(--ink))] hover:bg-[hsl(var(--surface-3))] border border-[hsl(var(--border))] focus-visible:ring-2 focus-visible:ring-[hsl(var(--focus))] transition-colors",
      "ghost": "text-[hsl(var(--ink))] hover:bg-[hsl(var(--surface-2))] transition-colors"
    },
    "sizes": {
      "sm": "h-8 px-3 text-sm",
      "md": "h-10 px-4 text-sm",
      "lg": "h-11 px-5 text-base"
    },
    "motion": "hover:scale-[1.01] active:scale-[0.99] transition-transform"
  },

  "pages": {
    "home": {
      "hero_style": "Subtle light gradient background using --g-hero (≤20% viewport) with soft grid texture overlay (image_urls.hero_texture).",
      "form_fields": [
        "url (input)",
        "crawl_depth (number)",
        "max_pages (number)",
        "device (select: Desktop/Mobile/Tablet)",
        "toggles: same-origin, respect-robots, watch-mode",
        "auth (accordion with username/password/token)"
      ],
      "components": [
        "Form, Input, Select, Switch, Accordion, Button, Table, Badge, Tabs"
      ],
      "recent_scans": "Table with sortable columns: URL, pages, duration, status, startedAt; status chip colors by severity palette.",
      "micro_interactions": [
        "On input focus: ring-[hsl(var(--focus))] ring-2",
        "On submit: show sonner toast with job id"
      ]
    },
    "scan_details": {
      "header_toolbar": [
        "search input",
        "filters: category, severity (select, checkbox group)",
        "buttons: pause/resume, download report (CSV/JSON/PDF)"
      ],
      "live_status": "SSE log stream panel with sticky header and filter controls.",
      "issues_table": "Sortable, paginated. Columns: Severity, Title, Page, Category, First seen, Evidence. Row click opens Issue Drawer.",
      "screenshot_viewer": "Drawer with pan/zoom, fit-to-screen, 1:1 controls; show selector highlight overlay.",
      "timeline": "Scrollable thumbnail strip at the bottom (ScrollArea + Snap). Hover scrubs screenshot preview.",
      "charts": "Severity distribution and errors-over-time via Recharts mini-sparkline"
    },
    "issue_drawer": {
      "structure": [
        "left: large screenshot (ZoomPanPinch) with highlight overlay",
        "right: Tabs — Details, Console, Network, Steps, Perf"
      ],
      "details_tab": "selector CSS path, element HTML snippet, bounding box metrics",
      "console_tab": "grouped by level, expandable stack traces with code mono font",
      "network_tab": "table of requests with method, status, time; expandable payloads",
      "steps_tab": "ordered list with copy-to-clipboard buttons",
      "perf_tab": "LCP/CLS/TTFB/INP cards with color by thresholds"
    }
  },

  "components": {
    "url_form": {
      "base": "./frontend/src/components/ui/form.jsx + input.jsx + select.jsx + switch.jsx + accordion.jsx + button.jsx",
      "notes": "Each control must include data-testid and visible label. Group advanced options in Accordion.",
      "testids": [
        "data-testid=\"scan-url-input\"",
        "data-testid=\"crawl-depth-input\"",
        "data-testid=\"max-pages-input\"",
        "data-testid=\"device-select\"",
        "data-testid=\"same-origin-switch\"",
        "data-testid=\"respect-robots-switch\"",
        "data-testid=\"watch-mode-switch\"",
        "data-testid=\"auth-accordion\"",
        "data-testid=\"start-scan-button\""
      ]
    },
    "issues_table": {
      "base": "./frontend/src/components/ui/table.jsx + badge.jsx + select.jsx",
      "states": ["loading skeleton", "empty state with action", "row-hover"],
      "row_click": "Opens Issue Drawer",
      "testids": [
        "data-testid=\"issues-table\"",
        "data-testid=\"issue-row\"",
        "data-testid=\"severity-badge\""
      ]
    },
    "drawer_viewer": {
      "base": "./frontend/src/components/ui/drawer.jsx + tabs.jsx + scroll-area.jsx + separator.jsx + button.jsx",
      "testids": [
        "data-testid=\"issue-drawer\"",
        "data-testid=\"screenshot-image\"",
        "data-testid=\"zoom-in-button\"",
        "data-testid=\"zoom-out-button\"",
        "data-testid=\"fit-button\"",
        "data-testid=\"tab-console\"",
        "data-testid=\"tab-network\"",
        "data-testid=\"tab-steps\""
      ]
    },
    "log_panel": {
      "base": "./frontend/src/components/ui/scroll-area.jsx + separator.jsx",
      "levels": {
        "info": "text-[hsl(var(--log-info))]",
        "warn": "text-[hsl(var(--log-warn))]",
        "error": "text-[hsl(var(--log-error))]"
      },
      "testids": ["data-testid=\"sse-log-panel\"", "data-testid=\"sse-log-line\""]
    },
    "filters_bar": {
      "base": "./frontend/src/components/ui/select.jsx + input.jsx + checkbox.jsx + button.jsx",
      "testids": ["data-testid=\"severity-filter\"", "data-testid=\"category-filter\"", "data-testid=\"search-input\""]
    }
  },

  "sample_code": {
    "home_page_skeleton.jsx": "import React from 'react';\nimport { Button } from './components/ui/button';\nimport { Input } from './components/ui/input';\nimport { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './components/ui/select';\nimport { Switch } from './components/ui/switch';\nimport { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from './components/ui/accordion';\nimport { Toaster, toast } from './components/ui/sonner';\n\nexport default function HomePage() {\n  function handleStart(e){\n    e.preventDefault();\n    toast.success('Scan started', { description: 'Tracking in Scan Details', duration: 2200 });\n  }\n  return (\n    <div className=\"min-h-screen bg-[hsl(var(--bg-soft))]\">\n      <div className=\"container mx-auto max-w-[960px] px-4 py-8\">\n        <h1 className=\"text-4xl sm:text-5xl lg:text-6xl font-semibold tracking-tight\">BugScout</h1>\n        <p className=\"mt-2 text-sm md:text-base text-[hsl(var(--ink-muted))]\">Launch an AI agent to explore your site and collect actionable bug evidence.</p>\n        <form onSubmit={handleStart} className=\"mt-6 grid grid-cols-1 gap-4 md:grid-cols-2\">\n          <Input data-testid=\"scan-url-input\" placeholder=\"https://your-site.com\" className=\"md:col-span-2\" />\n          <Input data-testid=\"crawl-depth-input\" type=\"number\" placeholder=\"Depth (e.g., 2)\" />\n          <Input data-testid=\"max-pages-input\" type=\"number\" placeholder=\"Max pages (e.g., 50)\" />\n          <div className=\"md:col-span-2\">\n            <Select data-testid=\"device-select\">\n              <SelectTrigger><SelectValue placeholder=\"Device: Desktop\" /></SelectTrigger>\n              <SelectContent>\n                <SelectItem value=\"desktop\">Desktop</SelectItem>\n                <SelectItem value=\"mobile\">Mobile</SelectItem>\n                <SelectItem value=\"tablet\">Tablet</SelectItem>\n              </SelectContent>\n            </Select>\n          </div>\n          <div className=\"flex items-center gap-6 md:col-span-2\">\n            <label className=\"flex items-center gap-2\"><Switch data-testid=\"same-origin-switch\" /> <span>Same-origin</span></label>\n            <label className=\"flex items-center gap-2\"><Switch data-testid=\"respect-robots-switch\" /> <span>Respect robots.txt</span></label>\n            <label className=\"flex items-center gap-2\"><Switch data-testid=\"watch-mode-switch\" /> <span>Watch mode</span></label>\n          </div>\n          <Accordion type=\"single\" collapsible className=\"md:col-span-2\" data-testid=\"auth-accordion\">\n            <AccordionItem value=\"auth\">\n              <AccordionTrigger>Authentication</AccordionTrigger>\n              <AccordionContent className=\"grid grid-cols-1 md:grid-cols-3 gap-3\">\n                <Input placeholder=\"Username\" />\n                <Input type=\"password\" placeholder=\"Password\" />\n                <Input placeholder=\"Token/Bearer\" />\n              </AccordionContent>\n            </AccordionItem>\n          </Accordion>\n          <div className=\"md:col-span-2 flex justify-end\">\n            <Button className=\"bg-[hsl(var(--primary))] text-white transition-colors\" data-testid=\"start-scan-button\">Start Scan</Button>\n          </div>\n        </form>\n      </div>\n      <Toaster />\n    </div>\n  );\n}",

    "sse_log_panel.jsx": "import React, { useEffect, useRef, useState } from 'react';\nimport { ScrollArea } from './components/ui/scroll-area';\n\nexport function LiveLogPanel(){\n  const [lines, setLines] = useState([]);\n  const scrollerRef = useRef(null);\n  useEffect(()=>{\n    const es = new EventSource('/api/scans/:id/logs');\n    es.onmessage = (e)=>{\n      const payload = JSON.parse(e.data || '{}');\n      setLines(prev=>[...prev, payload]);\n      queueMicrotask(()=>{\n        const el = scrollerRef.current;\n        if(el) el.scrollTop = el.scrollHeight;\n      });\n    };\n    return ()=> es.close();\n  },[]);\n  return (\n    <ScrollArea ref={scrollerRef} className=\"h-64 rounded border border-[hsl(var(--border))] bg-[hsl(var(--surface-1))]\" data-testid=\"sse-log-panel\">\n      <ul className=\"p-3 space-y-1 font-mono text-xs\">\n        {lines.map((l, i)=>{\n          const level = l.level || 'info';\n          const cls = level==='error' ? 'text-[hsl(var(--log-error))]' : level==='warn' ? 'text-[hsl(var(--log-warn))]' : 'text-[hsl(var(--log-info))]';\n          return <li key={i} className={cls} data-testid=\"sse-log-line\">[{l.ts}] {l.message}</li>;\n        })}\n      </ul>\n    </ScrollArea>\n  );\n}",

    "drawer_viewer.jsx": "import React from 'react';\nimport { Drawer, DrawerContent } from './components/ui/drawer';\nimport { Tabs, TabsList, TabsTrigger, TabsContent } from './components/ui/tabs';\nimport { Button } from './components/ui/button';\nimport { ScrollArea } from './components/ui/scroll-area';\nimport { TransformComponent, TransformWrapper } from 'react-zoom-pan-pinch';\n\nexport function IssueDrawer({open, onOpenChange, issue}){\n  return (\n    <Drawer open={open} onOpenChange={onOpenChange}>\n      <DrawerContent className=\"max-h-[92vh]\" data-testid=\"issue-drawer\">\n        <div className=\"grid grid-cols-1 lg:grid-cols-2 gap-4 p-4\">\n          <div className=\"bg-[hsl(var(--surface-1))] rounded border border-[hsl(var(--border))] overflow-hidden\">\n            <TransformWrapper wheel={{ step: 0.1 }} initialScale={1}>\n              {({ zoomIn, zoomOut, resetTransform }) => (\n                <div className=\"relative\">\n                  <div className=\"absolute z-10 right-2 top-2 flex gap-2\">\n                    <Button size=\"sm\" onClick={zoomIn} data-testid=\"zoom-in-button\">+</Button>\n                    <Button size=\"sm\" onClick={zoomOut} data-testid=\"zoom-out-button\">-</Button>\n                    <Button size=\"sm\" onClick={resetTransform} data-testid=\"fit-button\">Fit</Button>\n                  </div>\n                  <TransformComponent>\n                    <img src={issue?.screenshotUrl} alt=\"Issue screenshot\" className=\"w-full h-auto select-none\" data-testid=\"screenshot-image\"/>\n                  </TransformComponent>\n                </div>\n              )}\n            </TransformWrapper>\n          </div>\n          <div className=\"min-h-0\">\n            <Tabs defaultValue=\"details\">\n              <TabsList>\n                <TabsTrigger value=\"details\">Details</TabsTrigger>\n                <TabsTrigger value=\"console\" data-testid=\"tab-console\">Console</TabsTrigger>\n                <TabsTrigger value=\"network\" data-testid=\"tab-network\">Network</TabsTrigger>\n                <TabsTrigger value=\"steps\" data-testid=\"tab-steps\">Steps</TabsTrigger>\n                <TabsTrigger value=\"perf\">Perf</TabsTrigger>\n              </TabsList>\n              <TabsContent value=\"details\">\n                <div className=\"text-sm space-y-2\">\n                  <div><span className=\"text-[hsl(var(--ink-muted))]\">Selector:</span> <code className=\"font-mono\">{issue?.selector}</code></div>\n                  <div><span className=\"text-[hsl(var(--ink-muted))]\">Page:</span> {issue?.page}</div>\n                </div>\n              </TabsContent>\n              <TabsContent value=\"console\">\n                <ScrollArea className=\"h-64\"><pre className=\"font-mono text-xs\">{issue?.console?.join('\n')}</pre></ScrollArea>\n              </TabsContent>\n              <TabsContent value=\"network\">\n                <ScrollArea className=\"h-64\"><pre className=\"font-mono text-xs\">{JSON.stringify(issue?.network, null, 2)}</pre></ScrollArea>\n              </TabsContent>\n              <TabsContent value=\"steps\">\n                <ol className=\"list-decimal pl-6 text-sm space-y-1\">{(issue?.steps||[]).map((s,i)=>(<li key={i}>{s}</li>))}</ol>\n              </TabsContent>\n              <TabsContent value=\"perf\">\n                <div className=\"grid grid-cols-2 gap-2 text-sm\">\n                  {(issue?.perf||[]).map((m,i)=>(<div key={i} className=\"rounded border p-2\"><div className=\"text-[hsl(var(--ink-muted))]\">{m.label}</div><div className=\"text-lg font-semibold\">{m.value}</div></div>))}\n                </div>\n              </TabsContent>\n            </Tabs>\n          </div>\n        </div>\n      </DrawerContent>\n    </Drawer>\n  );\n}"
  },

  "motion_interactions": {
    "principles": [
      "Functional first: feedback and clarity over flair",
      "Use transition-colors, transition-opacity, transition-transform — never universal 'transition: all'",
      "Entrance: fade+slide-y-1 for dropdowns/drawers, table rows staggered 15ms",
      "Hover: slight scale (≤1.02) on prominent buttons only"
    ],
    "easing": "cubic-bezier(0.22, 1, 0.36, 1)",
    "durations_ms": { "fast": 120, "base": 180, "slow": 240 }
  },

  "accessibility_testing": {
    "data_testid_rule": "All interactive and key information elements MUST include data-testid in kebab-case describing the role.",
    "examples": [
      "login-form-submit-button",
      "scan-details-download-json-button",
      "issues-table-row-<id>"
    ],
    "focus": "Always provide :focus-visible rings with --focus color",
    "contrast": "Maintain WCAG AA (4.5:1) for text vs surface"
  },

  "charts": {
    "library": "Recharts",
    "install": "npm i recharts",
    "usage": "Mini bar or line charts for issue trend. Use text-[hsl(var(--ink))] labels, avoid gradients; solid fills only."
  },

  "extra_libraries": [
    { "name": "framer-motion", "install": "npm i framer-motion", "usage": "Row entrance and toolbar fade/slide. Limit to layout transitions; avoid overuse." },
    { "name": "react-zoom-pan-pinch", "install": "npm i react-zoom-pan-pinch", "usage": "Pan/zoom in screenshot viewer; provide Fit, +, - controls with testids." },
    { "name": "react-syntax-highlighter", "install": "npm i react-syntax-highlighter", "usage": "Optional syntax highlighting for console/network payloads." }
  ],

  "component_path": {
    "button": "./frontend/src/components/ui/button.jsx",
    "input": "./frontend/src/components/ui/input.jsx",
    "select": "./frontend/src/components/ui/select.jsx",
    "switch": "./frontend/src/components/ui/switch.jsx",
    "accordion": "./frontend/src/components/ui/accordion.jsx",
    "table": "./frontend/src/components/ui/table.jsx",
    "tabs": "./frontend/src/components/ui/tabs.jsx",
    "drawer": "./frontend/src/components/ui/drawer.jsx",
    "scroll_area": "./frontend/src/components/ui/scroll-area.jsx",
    "badge": "./frontend/src/components/ui/badge.jsx",
    "separator": "./frontend/src/components/ui/separator.jsx",
    "skeleton": "./frontend/src/components/ui/skeleton.jsx",
    "sonner_toast": "./frontend/src/components/ui/sonner.jsx"
  },

  "image_urls": [
    {
      "category": "hero_texture",
      "description": "Intricate tech grid for subtle overlay in hero (opacity 5–8%)",
      "url": "https://images.unsplash.com/photo-1744752202255-f07de8105e66?crop=entropy&cs=srgb&fm=jpg&q=85"
    },
    {
      "category": "panel_texture",
      "description": "Hex texture for dark mode elevated panels (very subtle mask)",
      "url": "https://images.unsplash.com/photo-1740345688853-e30046759b5e?crop=entropy&cs=srgb&fm=jpg&q=85"
    },
    {
      "category": "cinematic_detail",
      "description": "Abstract neon traces for empty states / decorative banner (use sparingly)",
      "url": "https://images.pexels.com/photos/18545023/pexels-photo-18545023.jpeg"
    }
  ],

  "gradients": {
    "rules": [
      "Never use dark saturated combos or purple/pink stacks",
      "Max 20% viewport coverage",
      "Use only on section backgrounds or decorative accents — not content blocks"
    ],
    "approved_examples": [
      "from-[hsl(188_85%_96%)] via-[hsl(201_91%_95%)] to-[hsl(188_85%_96%)]",
      "from-white to-[hsl(188_85%_97%)]"
    ],
    "fallback": "If gradient harms readability, switch to solid bg-[hsl(var(--bg-soft))]"
  },

  "micro_interactions": [
    "Buttons: transition-colors, subtle shadow on hover (shadow-[0_4px_16px_hsl(var(--shadow))])",
    "Table rows: hover:bg-[hsl(var(--surface-2))] focus-visible:ring-2",
    "Tabs: underline motion indicator via border-b transition-colors",
    "Timeline: horizontal scroll with scroll-snap-x, snap-center thumbnails"
  ],

  "accessibility": {
    "keyboard": ["All controls focusable with Tab", "Drawer closable with Esc", "Skip-to-content link on top"],
    "aria": ["Provide aria-live=polite for SSE status summary", "Button labels include verbs: 'Start Scan', 'Download JSON'"]
  },

  "instructions_to_main_agent": [
    "Add the semantic color tokens into src/index.css :root and .dark blocks; map Tailwind theme to these tokens.",
    "Use shadcn components exclusively for primitives listed in component_path.",
    "Every interactive element must include data-testid in kebab-case reflecting role.",
    "Implement mobile-first: single-column stacks, progressively enhance to grid at md.",
    "Respect Gradient Restriction Rule — keep gradients in hero only and ≤20% viewport.",
    "Do not center-align the entire app container; left-align reading areas.",
    "Never use universal 'transition: all'; specify only needed properties.",
    "Use mono font for logs, code, selectors, and metrics.",
    "If calendar/date is ever needed, use shadcn calendar.jsx.",
    "Use sonner.jsx for toasts; place <Toaster /> at app root."
  ],

  "inspiration_sources": {
    "dribbble": [
      "https://dribbble.com/tags/developer-dashboard",
      "https://dribbble.com/tags/bug-tracker"
    ],
    "behance": [
      "https://www.behance.net/search/projects/bug%20reporting?locale=en_US"
    ],
    "notes": "Adopt a clean dev-tools aesthetic: strong grid, high contrast, monospace for logs, cyan/teal accents."
  }
}


<General UI UX Design Guidelines>  
    - You must **not** apply universal transition. Eg: `transition: all`. This results in breaking transforms. Always add transitions for specific interactive elements like button, input excluding transforms
    - You must **not** center align the app container, ie do not add `.App { text-align: center; }` in the css file. This disrupts the human natural reading flow of text
   - NEVER: use AI assistant Emoji characters like`🤖🧠💭💡🔮🎯📚🎭🎬🎪🎉🎊🎁🎀🎂🍰🎈🎨🎰💰💵💳🏦💎🪙💸🤑📊📈📉💹🔢🏆🥇 etc for icons. Always use **FontAwesome cdn** or **lucid-react** library already installed in the package.json

 **GRADIENT RESTRICTION RULE**
NEVER use dark/saturated gradient combos (e.g., purple/pink) on any UI element.  Prohibited gradients: blue-500 to purple 600, purple 500 to pink-500, green-500 to blue-500, red to pink etc
NEVER use dark gradients for logo, testimonial, footer etc
NEVER let gradients cover more than 20% of the viewport.
NEVER apply gradients to text-heavy content or reading areas.
NEVER use gradients on small UI elements (<100px width).
NEVER stack multiple gradient layers in the same viewport.

**ENFORCEMENT RULE:**
    • Id gradient area exceeds 20% of viewport OR affects readability, **THEN** use solid colors

**How and where to use:**
   • Section backgrounds (not content backgrounds)
   • Hero section header content. Eg: dark to light to dark color
   • Decorative overlays and accent elements only
   • Hero section with 2-3 mild color
   • Gradients creation can be done for any angle say horizontal, vertical or diagonal

- For AI chat, voice application, **do not use purple color. Use color like light green, ocean blue, peach orange etc**

</Font Guidelines>

- Every interaction needs micro-animations - hover states, transitions, parallax effects, and entrance animations. Static = dead. 
   
- Use 2-3x more spacing than feels comfortable. Cramped designs look cheap.

- Subtle grain textures, noise overlays, custom cursors, selection states, and loading animations: separates good from extraordinary.
   
- Before generating UI, infer the visual style from the problem statement (palette, contrast, mood, motion) and immediately instantiate it by setting global design tokens (primary, secondary/accent, background, foreground, ring, state colors), rather than relying on any library defaults. Don't make the background dark as a default step, always understand problem first and define colors accordingly
    Eg: - if it implies playful/energetic, choose a colorful scheme
           - if it implies monochrome/minimal, choose a black–white/neutral scheme

**Component Reuse:**
	- Prioritize using pre-existing components from src/components/ui when applicable
	- Create new components that match the style and conventions of existing components when needed
	- Examine existing components to understand the project's component patterns before creating new ones

**IMPORTANT**: Do not use HTML based component like dropdown, calendar, toast etc. You **MUST** always use `/app/frontend/src/components/ui/ ` only as a primary components as these are modern and stylish component

**Best Practices:**
	- Use Shadcn/UI as the primary component library for consistency and accessibility
	- Import path: ./components/[component-name]

**Export Conventions:**
	- Components MUST use named exports (export const ComponentName = ...)
	- Pages MUST use default exports (export default function PageName() {...})

**Toasts:**
  - Use `sonner` for toasts"
  - Sonner component are located in `/app/src/components/ui/sonner.tsx`

Use 2–4 color gradients, subtle textures/noise overlays, or CSS-based noise to avoid flat visuals.
</General UI UX Design Guidelines>
