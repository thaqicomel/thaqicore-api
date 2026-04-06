# thaqicore Go SDK

Coming soon.

```bash
go get github.com/thaqicomel/thaqicore-api/sdk/go
```

```go
tc := thaqicore.New("tc_your_key")

// Store a memory
tc.Store(ctx, thaqicore.MemoryStore{
    UserID: "user_123",
    System: "semantic",
    Content: "Prefers Go",
})

// Recall memories
memories, _ := tc.Recall(ctx, thaqicore.MemoryRecall{
    UserID: "user_123",
    System: "semantic",
    Limit: 5,
})

// Consolidate
result, _ := tc.Consolidate(ctx, "user_123")
```
