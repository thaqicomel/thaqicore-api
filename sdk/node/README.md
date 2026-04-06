# thaqicore Node SDK

Coming soon.

```bash
npm install @thaqicore/sdk
```

```javascript
import { ThaqiCore } from '@thaqicore/sdk';

const tc = new ThaqiCore({ apiKey: 'tc_your_key' });

// Store a memory
await tc.store({ userId: 'user_123', system: 'semantic', content: 'Prefers TypeScript' });

// Recall memories
const memories = await tc.recall({ userId: 'user_123', system: 'semantic', limit: 5 });

// Consolidate
const result = await tc.consolidate({ userId: 'user_123' });
```
