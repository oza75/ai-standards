# System Design

The building blocks you assemble into a scalable, available, reliable
backend: how requests reach a server, how data is stored and replicated,
how load is spread, how work is deferred, and the theorems that bound
what any distributed system can promise. This file is a learning
reference — a full article the librarian reads and digests from, not a
digest itself.

Most of the material below is grounded in Donne Martin's **System Design
Primer**, which is licensed **CC-BY-4.0**; where its wording is close,
that is deliberate and attributed. The Primer in turn distills sources
like Kleppmann's *Designing Data-Intensive Applications*. Blocks the
Primer covers thinly (rate limiting, idempotency, consistent hashing,
PACELC, bloom filters, quorum, leader election, heartbeats,
WebSockets/SSE) are grounded in the web sources cited at the end of each
entry.

Each entry follows the same four beats:

- **What it is** — the one-paragraph definition.
- **How it works** — the mechanics.
- **When to use / trade-offs** — where it fits and what it costs.
- **Source** — where to read more.

Primary attribution for the unmarked entries:
<https://github.com/donnemartin/system-design-primer> (CC-BY-4.0).

---

## Group 1 — Back-of-the-envelope estimation

Before designing anything, sanity-check it with rough numbers. Two
tables make almost every estimate tractable: powers of two (for storage
and counts) and latency numbers (for time budgets).

### Powers of two

**What it is.** A lookup that turns "2^n bytes" into human units, so you
can size storage and throughput in your head.

**How it works.** Each factor of ~1000 is another power of ten grouped
onto a power of two:

| Power | Approx value | Bytes unit |
|-------|--------------|------------|
| 2^10  | ~1 thousand  | 1 KB       |
| 2^20  | ~1 million   | 1 MB       |
| 2^30  | ~1 billion   | 1 GB       |
| 2^40  | ~1 trillion  | 1 TB       |

So a table of 1 billion rows at 100 bytes each is ~100 GB; a 4-byte
`INT` holds numbers up to 2^32 (~4 billion).

**When to use / trade-offs.** Use it to reject infeasible designs early
("that won't fit in RAM") and to size the number of shards or servers.
It is an order-of-magnitude tool, not a capacity plan — follow a
promising estimate with a real benchmark.

**Source.** System Design Primer, *Appendix → Powers of two table*.

### Latency numbers every programmer should know

**What it is.** A canonical set of operation latencies spanning nine
orders of magnitude, from a CPU cache hit to an intercontinental
round-trip. Popularized by Jeff Dean.

**How it works.** The reference points (approximate, modern hardware):

| Operation                          | Latency          |
|------------------------------------|------------------|
| L1 cache reference                 | ~0.5 ns          |
| L2 cache reference                 | ~7 ns            |
| Main memory reference              | ~100 ns          |
| SSD random read (4 KB)             | ~150 μs          |
| Round-trip within a datacenter     | ~500 μs          |
| HDD seek                           | ~10 ms           |
| Round-trip CA ↔ Netherlands        | ~150 ms          |

Sequential-read throughput to remember: HDD ~30 MB/s, SSD ~1 GB/s, main
memory ~4 GB/s. Reading 1 MB sequentially from memory is ~250 μs; from
SSD ~1 ms; from disk ~20 ms.

Two derived rules of thumb: **memory is fast, disk is slow** (avoid disk
seeks where possible), and **a round-trip within the same datacenter is
cheap relative to one across the ocean** (keep chatty communication
local).

**When to use / trade-offs.** Use these to build a time budget — if a
request must answer in 200 ms and one leg is a 150 ms cross-continent
hop, you have almost no budget left for anything else. The exact figures
drift with hardware generations; treat them as ratios, not constants.

**Source.** System Design Primer, *Latency numbers every programmer
should know*.

---

## Group 2 — Networking and the edge

How a request travels from a browser to your application, and the
infrastructure that sits in front of the application to make that travel
fast, safe, and balanced.

### DNS (Domain Name System)

**What it is.** A hierarchical, distributed system that translates a
human domain name (`www.example.com`) into an IP address.

**How it works.** A lookup walks the hierarchy — authoritative
nameservers at the top, then ISP/router resolvers, then the OS and
browser cache — each layer caching results for a time-to-live (TTL) set
by the record. Common record types: **A** maps a name to an IP,
**CNAME** maps a name to another name (or A record), **NS** names the
DNS servers for a domain, **MX** names mail servers. Managed DNS can
route with strategies beyond simple lookup: **weighted round-robin**
(shift traffic between clusters, drain a cluster for maintenance, run
A/B tests), **latency-based** routing, and **geolocation-based**
routing.

**When to use / trade-offs.** You always need it; the design choices are
about TTLs and routing policy. Costs: a DNS lookup adds a small delay
before the first byte; managing DNS is its own operational surface; DNS
infrastructure is a DDoS target (a large attack on a DNS provider can
take major sites offline).

**Source.** System Design Primer, *Domain name system*.

### CDN (Content Delivery Network)

**What it is.** A globally distributed network of proxy servers that
serves content from a location physically close to the user, cutting
round-trip latency and offloading the origin.

**How it works.** Two fill strategies:

- **Push CDN** — you upload content to the CDN and own its expiry and
  updates. Traffic to the CDN happens only when content changes.
  Minimizes bandwidth to the origin but maximizes storage on the CDN.
  Best for **low-traffic sites or content that changes rarely**.
- **Pull CDN** — the CDN fetches content from the origin on the first
  user request, then caches it for its TTL. Minimizes storage on the CDN
  but can cause redundant pulls when files expire before they change.
  Best for **high-traffic sites**, where load spreads more evenly.

CDNs traditionally serve static assets (HTML/CSS/JS, images, video);
some (e.g. CloudFront) also front dynamic content.

**When to use / trade-offs.** Use when users are geographically spread
and much of the payload is cacheable. Costs: CDN bills scale with
traffic and can be significant; content can be stale until its TTL
expires; you may need URL rewriting to route assets through the CDN.

**Source.** System Design Primer, *Content delivery network*.

### Load balancers

**What it is.** A component that distributes incoming client requests
across a pool of servers, so no single server is overwhelmed and any
unhealthy server is taken out of rotation.

**How it works.** It sits in front of the servers and routes each
request by an algorithm; health checks stop it sending traffic to a
server that fails. Load balancers can be hardware or software (HAProxy,
NGINX). They operate at one of two network layers:

- **Layer 4 (transport)** — routes on IP addresses, ports, and TCP/UDP
  headers, forwarding packets to and from the upstream server, often
  doing Network Address Translation (NAT). It does not inspect
  payloads, so it is cheap and low-overhead.
- **Layer 7 (application)** — terminates the connection, reads the
  message (headers, cookies, URL, body), makes a routing decision, then
  opens a connection to the chosen server. Can route, say, video traffic
  and billing traffic to different pools. More flexible, at a small
  latency and compute cost that is minor on modern hardware.

Common **algorithms**: random, round-robin or weighted round-robin,
least-loaded (fewest connections / lowest utilization), and
session-/cookie-based persistence ("sticky sessions"). To spread load
across a *stateless* fleet, keep session state out of the app servers —
put it in a shared database or a persistent cache like Redis or
Memcached.

**When to use / trade-offs.** Any horizontally scaled service needs one.
It also removes the app servers as single points of failure — but the
load balancer itself becomes one unless you run it in a failover pair
(see availability patterns). It adds operational complexity, and an
under-provisioned load balancer becomes the bottleneck.

**Source.** System Design Primer, *Load balancer*.

### Reverse proxy vs. forward proxy

**What it is.** Both are intermediaries, but they face opposite
directions. A **forward proxy** sits in front of *clients* and forwards
their requests out to the internet (client-side anonymity, egress
filtering). A **reverse proxy** sits in front of *servers* and presents
a single public interface to clients, forwarding their requests to the
right backend.

**How it works.** A reverse proxy (which a web server like NGINX can act
as) centralizes services and adds capabilities the backends then don't
each have to: **security** (hide backend topology, blacklist IPs, cap
connections per client), **SSL termination** (decrypt inbound and
encrypt outbound so backends skip that expensive work), **compression**,
**caching** of responses, and **serving static content** directly.
Because clients only ever see the proxy's IP, you can add, remove, or
reconfigure backends invisibly.

**When to use / trade-offs.** A reverse proxy is useful even with a
*single* backend — that is what distinguishes it from a load balancer,
which exists to spread traffic across *many* equivalent servers.
(NGINX/HAProxy do both.) Costs: it adds a component to operate, and a
lone reverse proxy is a single point of failure unless configured for
failover.

**Source.** System Design Primer, *Reverse proxy (web server)*.

### Application layer — microservices vs. monolith

**What it is.** Separating the web tier (serving requests) from the
application tier (business logic) so each scales independently; and, at
the extreme of that separation, decomposing the application tier into
**microservices** — a suite of small, independently deployable services
each owning one business capability and talking over lightweight
protocols. The opposite is the **monolith**: one deployable unit.

**How it works.** Splitting web from app lets you scale and configure
each layer on its own. Microservices push this further: each service is
its own process with its own datastore and deploy cadence, run by a
small autonomous team, following the single-responsibility principle.
Services find each other through **service discovery** (Consul, etcd,
Zookeeper), which tracks names/addresses/ports and runs health checks
(often an HTTP endpoint), and can double as a key-value store for shared
config.

**When to use / trade-offs.** Microservices suit large orgs that need
teams to ship independently and parts of the system to scale
differently. The cost is operational: many deployables, network calls
between them, distributed debugging, and eventual-consistency across
service boundaries — a monolith is simpler until that coordination cost
is worth paying. This is a brief cross-reference; see
`architectural-patterns.md` for the full treatment of monolith,
microservices, event-driven, and related structures.

**Source.** System Design Primer, *Application layer*,
*Microservices*.

---

## Group 3 — Databases

Where the data lives. The Primer frames scaling relational databases as
five techniques (replication, federation, sharding, denormalization, SQL
tuning), then contrasts that with the NoSQL families.

### RDBMS and ACID

**What it is.** A relational database is a collection of tables related
by keys, managed to give **ACID** guarantees on transactions.

**How it works.** ACID is the contract a transaction upholds:

- **Atomicity** — the transaction is all-or-nothing.
- **Consistency** — it moves the database from one valid state to
  another.
- **Isolation** — concurrent transactions produce the same result as if
  they ran serially.
- **Durability** — once committed, it survives crashes.

**When to use / trade-offs.** Reach for an RDBMS when data is
structured, relationships need joins, and you need transactional
correctness (money, inventory). The techniques below exist because a
single RDBMS eventually hits read, write, or size limits.

**Source.** System Design Primer, *Relational database management
system*.

### Replication — master-slave and master-master

**What it is.** Keeping copies of the data on more than one database node
for read scaling and availability.

**How it works.**

- **Master-slave** — the master serves reads and writes and replicates
  writes to one or more slaves, which serve reads only (and can
  replicate onward in a tree). If the master fails, the system can run
  read-only until a slave is promoted or a new master is provisioned.
- **Master-master** — two (or more) masters each serve reads and writes
  and sync with each other. If one master fails, the system still serves
  reads and writes through the other.

**When to use / trade-offs.** Master-slave suits read-heavy workloads;
master-master adds write availability and locality but needs a load
balancer or app logic to pick the write target, and it either loosens
consistency (violating ACID) or raises write latency to coordinate.
Replication costs common to both: potential **data loss** if the master
fails before a write replicates; read replicas can bottleneck on
replaying writes; more slaves means more **replication lag**; and it all
adds hardware and complexity.

**Source.** System Design Primer, *Replication* (Database section).

### Federation

**What it is.** Also called functional partitioning: splitting one
database into several by *function* — e.g. separate databases for users,
products, and forums.

**How it works.** Each functional database takes only its slice of the
read/write traffic, which means smaller working sets, better cache
locality, and — because there is no single central master serializing
every write — more writes happening in parallel.

**When to use / trade-offs.** Good when the schema breaks cleanly along
functional lines and no single function is itself too big. Costs: it is
ineffective if one function or table dominates; application logic must
know which database to talk to; joins **across** functional databases
become application-side work; and it adds hardware and complexity.

**Source.** System Design Primer, *Federation*.

### Sharding (horizontal partitioning)

**What it is.** Distributing rows of the *same* logical dataset across
multiple databases, each holding a subset (a shard) — e.g. users A–M on
one shard, N–Z on another.

**How it works.** Each shard sees less read/write traffic, needs less
replication, gets more cache hits, and has smaller indexes (so queries
run faster). Writes go to different shards in parallel, raising
throughput; a single shard failure, with replication, is survivable.
The shard key can be range-based, hash-based, or directory-based;
**consistent hashing** (below) is how you shard while minimizing data
movement when shards are added or removed.

**When to use / trade-offs.** Use when one dataset outgrows a single
node's storage or write capacity. Costs: application logic must route to
the right shard; data can distribute unevenly (a "celebrity" user's
shard runs hot); **rebalancing** is hard; and cross-shard joins are
difficult. Plus the usual hardware and complexity.

**Source.** System Design Primer, *Sharding*.

### Denormalization

**What it is.** Deliberately storing redundant copies of data to avoid
expensive joins at read time — trading write cost and storage for read
speed.

**How it works.** You keep the same fact in multiple tables so a read
hits one place instead of joining several. Some databases (PostgreSQL,
Oracle) automate this with **materialized views** that maintain the
redundant copy for you. Denormalization is especially valuable once
federation or sharding has scattered related data across nodes, making
joins cross-network.

**When to use / trade-offs.** Use on read-heavy systems where joins are
the bottleneck. Costs: data is duplicated (must be kept in sync), the
schema grows more complex, and a write-heavy workload against a
denormalized store can actually perform *worse* because every write
touches multiple copies.

**Source.** System Design Primer, *Denormalization*.

### SQL tuning and indexing

**What it is.** Making a relational database fast by benchmarking,
profiling, tightening the schema, adding the right indexes, and
rewriting queries.

**How it works.** First **benchmark** (simulate load with a tool like
`ab`) and **profile** (turn on the slow-query log) to find the real
bottleneck. Then:

- **Schema** — use fixed-length `CHAR` for fast random access over
  `VARCHAR` where lengths are fixed; `TEXT` for large blocks; `INT` for
  numbers up to 2^32; `DECIMAL` (not float) for currency; store the
  *location* of a BLOB, not the BLOB itself; set `NOT NULL` where
  possible to help the query planner.
- **Indexing** — index columns used in `SELECT`, `WHERE`, `ORDER BY`,
  `GROUP BY`, and `JOIN`. Indexes are usually self-balancing **B-trees**,
  giving logarithmic lookups/inserts/deletes. They cost extra memory and
  slow down writes (each write updates the index), so during a bulk load
  it can pay to drop indexes and rebuild them afterward.
- **Queries** — avoid expensive joins with denormalization; partition
  hot rows into their own table so they stay in memory; tune the query
  cache carefully (it can hurt in some cases).

**When to use / trade-offs.** Always tune before scaling out — a good
index often removes the need for more hardware. The trade-off is always
the same: indexes and denormalization speed reads at the cost of slower
writes and more storage.

**Source.** System Design Primer, *SQL tuning*.

### NoSQL and BASE

**What it is.** A family of non-relational stores that trade ACID and
joins for scale, flexible schemas, and high write throughput. Their
consistency model is usually **BASE** rather than ACID.

**How it works.** BASE stands for **Basically Available** (the system
answers), **Soft state** (state may change without input, due to
eventual convergence), and **Eventual consistency** (given no new
writes, replicas converge over time). Data is denormalized and joins are
done in application code. The four data models:

- **Key-value store** — a distributed hash table: O(1) reads/writes by
  key, often memory- or SSD-backed, keys sometimes kept in
  lexicographic order for range scans. Simplest model; best for
  fast-changing data and cache layers. Examples: Redis, Memcached.
- **Document store** — key-value where the value is a document
  (JSON/XML/binary) you can query by its internal structure. Documents
  in a collection may have different fields. Best for semi-structured,
  occasionally-changing data. Examples: MongoDB, CouchDB, DynamoDB.
- **Wide-column store** — a nested map, `ColumnFamily<RowKey,
  Columns<ColKey, Value, Timestamp>>`: columns grouped into column
  families, timestamps for versioning and conflict resolution. High
  availability and scalability on very large datasets. Examples:
  Bigtable, HBase, Cassandra.
- **Graph database** — nodes (records) connected by arcs
  (relationships), optimized for many-to-many and deeply relational
  data like social graphs. Newer, with fewer tools; often reached via a
  REST API. Examples: Neo4j.

**When to use / trade-offs.** Choose **SQL** for structured, relational
data needing joins and ACID transactions, with mature tooling. Choose
**NoSQL** for semi-structured or schema-flexible data, non-relational
access patterns, very high write throughput / IOPS, TB–PB scale, or
rapid-ingest data like clickstreams, logs, leaderboards, shopping carts,
and lookup tables. The cost of NoSQL is weaker consistency and joins
pushed into your application.

**Source.** System Design Primer, *NoSQL*, *SQL or NoSQL*.

---

## Group 4 — Caching

Storing the result of expensive work close to where it is needed so the
next request skips the work. "There are only two hard things in computer
science: cache invalidation and naming things" is the caching chapter's
running joke for a reason.

### Where to cache

**What it is.** A cache can live at any hop between the user and the
database; each layer catches a different slice of load.

**How it works.** The layers, outermost first:

- **Client caching** — in the browser or OS.
- **CDN caching** — at the edge (see CDN above).
- **Web-server caching** — a reverse proxy (or Varnish) serves cached
  static and dynamic responses directly.
- **Application caching** — an in-memory store (Redis, Memcached) holds
  hot data in RAM, far faster than a disk-backed database; RAM is
  limited, so entries are evicted by a policy like LRU. Redis adds
  optional persistence and rich data structures (sorted sets, lists).
- **Database caching** — the database's own buffer/query caches.

You can cache at different **granularities**: a single row, a query's
result set, a fully-formed serializable object, or fully-rendered HTML.
Avoid file-based caching on app servers — it complicates cloning and
autoscaling.

**When to use / trade-offs.** Caching improves page-load times and
shields the database from spikes and uneven load. The universal cost is
**staleness** and the difficulty of invalidation — the more layers, the
more places a stale copy can hide.

**Source.** System Design Primer, *Cache* (layers and levels).

### Cache patterns — aside, through, behind, refresh-ahead

**What it is.** Four strategies for how the application, cache, and
database interact on reads and writes.

**How it works.**

- **Cache-aside (lazy loading)** — the application talks to both stores.
  On a read it checks the cache; on a miss it loads from the database,
  writes the value into the cache, and returns it. Only requested data
  is ever cached. Costs: each miss is three trips (noticeable latency);
  data can go stale if the database is updated without expiring the
  cache; a fresh cache node starts cold. Typical with Memcached.
- **Write-through** — the application writes to the cache, which
  *synchronously* writes to the database, then returns. Reads are then
  fast and data is never stale. Costs: writes are slower (two hops); a
  new node misses existing data until it is updated; much written data
  may never be read (mitigate with a TTL).
- **Write-behind (write-back)** — the application writes to the cache,
  which *asynchronously* flushes to the database later. Write
  performance is high. Cost: data loss if the cache fails before the
  flush; more complex to implement.
- **Refresh-ahead** — the cache proactively refreshes recently-accessed
  entries *before* they expire. If access predictions are good, reads
  see lower latency. If predictions are poor, it does needless work and
  can perform worse than no refresh-ahead.

**When to use / trade-offs.** Cache-aside is the default and most
common; write-through pairs with it when reads must never be stale;
write-behind suits write-heavy workloads that tolerate some loss risk;
refresh-ahead helps predictable, latency-sensitive read patterns. Every
pattern must solve invalidation — a single data change can invalidate
many cached queries (cascading), and complex query results are hard to
invalidate precisely.

**Source.** System Design Primer, *Cache* (When to update the cache).

### Eviction policies

**What it is.** The rule a bounded cache uses to decide which entry to
drop when it is full.

**How it works.** The common policies: **LRU** (least recently used —
evict the entry unused for the longest; the default, cheap and
effective for temporal locality), **LFU** (least frequently used — evict
the least-accessed), **FIFO** (evict the oldest inserted), **MRU**
(most recently used), and **random**. Time-based **TTL** expiry is
orthogonal and often layered on top. LRU is what the Primer names for
in-memory application caches.

**When to use / trade-offs.** LRU is the safe default. LFU protects
frequently-hit "hot" keys better but needs frequency counters and can
cling to entries that were hot once and never again. There is no free
lunch: every policy is a bet about which past access predicts a future
one.

**Source.** ashishps1, *awesome-system-design-resources* → Cache
Eviction Policies; GeeksforGeeks, *Cache eviction strategies*.

---

## Group 5 — Asynchronism

Doing expensive work outside the request path so the user is not blocked
waiting for it.

### Message queues and task queues

**What it is.** A buffer that receives, holds, and delivers work so
producers and consumers run at their own pace. A **message queue** moves
messages; a **task queue** carries tasks plus their data, runs them, and
delivers results (often with scheduling).

**How it works.** The application publishes a job to the queue, tells the
user its status, and returns immediately; a worker picks the job up and
processes it in the background, signalling completion when done. The
user is never blocked. The client can show an **optimistic** result —
e.g. a posted tweet appears instantly to the author even though fanning
it out to followers takes longer. Common brokers: **Redis** (simple, but
messages can be lost), **RabbitMQ** (popular, AMQP, self-hosted),
**Amazon SQS** (hosted, but higher latency and possible duplicate
delivery). Task-queue example: **Celery** (Python, with scheduling).

**When to use / trade-offs.** Use for slow or spiky work — sending
email, encoding video, fanning out notifications, batch jobs. Cost:
cheap or real-time operations are better done synchronously; queues add
latency and moving parts, and at-least-once brokers force you to make
consumers idempotent (see below).

**Source.** System Design Primer, *Asynchronism* (Message queues, Task
queues).

### Back pressure

**What it is.** A mechanism that stops an overwhelmed queue from growing
without bound by pushing the overload back onto clients.

**How it works.** If producers outrun consumers, the queue grows past
memory, causing cache misses, disk reads, and worse throughput —
a downward spiral. Back pressure **caps the queue size**; once full, the
system rejects new work, typically returning HTTP **503 (Service
Unavailable)** so throughput on the already-queued jobs stays high.
Clients are expected to **retry with exponential backoff**.

**When to use / trade-offs.** Any bounded async system needs a
saturation policy or it fails catastrophically under load. The trade-off
is that back pressure turns overload into visible, recoverable rejection
rather than silent collapse — clients must handle 503 and back off.

**Source.** System Design Primer, *Asynchronism* (Back pressure).

---

## Group 6 — Communication

The protocols requests travel over, and the API styles built on them.

### HTTP

**What it is.** A stateless request-response protocol at the application
layer: a client issues a request, a server returns content and a status
code.

**How it works.** Each request/response is self-contained and can pass
through intermediaries (proxies, caches, load balancers). The **verbs**
carry semantics that matter for caching and retries:

| Verb   | Meaning          | Idempotent | Safe | Cacheable        |
|--------|------------------|-----------|------|------------------|
| GET    | read             | yes       | yes  | yes              |
| POST   | create / process | no        | no   | if fresh info    |
| PUT    | create / replace | yes       | no   | no               |
| PATCH  | partial update   | no        | no   | if fresh info    |
| DELETE | remove           | yes       | no   | no               |

HTTP runs over TCP (or, in HTTP/3, over QUIC/UDP).

**When to use / trade-offs.** The default for web APIs and browser
traffic. Its verb semantics are the backbone of REST and of safe
retries. Being stateless is what makes it scale horizontally.

**Source.** System Design Primer, *Communication → HTTP*.

### TCP vs. UDP

**What it is.** The two transport protocols. **TCP** is
connection-oriented and reliable; **UDP** is connectionless and
best-effort.

**How it works.** **TCP** sets up a connection with a three-way
handshake, then guarantees that all packets arrive, in order, and
uncorrupted — via sequence numbers, checksums, acknowledgements with
retransmission, and flow/congestion control. Those guarantees cost
latency and efficiency, and each connection holds memory (thousands of
concurrent connections add up; connection pooling helps). **UDP** just
fires datagrams with no delivery or ordering guarantee and no
congestion control — leaner, and able to broadcast to a whole subnet
(used by DHCP, where the client has no IP yet).

**When to use / trade-offs.** Use **TCP** when correctness matters more
than latency: web, databases, SMTP, FTP, SSH. Use **UDP** when late data
is worse than lost data: VoIP, video chat, live streaming, multiplayer
games — or when you will implement your own error correction. The
one-line rule: TCP for reliability, UDP for low latency.

**Source.** System Design Primer, *Communication → TCP*, *UDP*.

### RPC vs. REST

**What it is.** Two API styles. **RPC** makes a call to a remote server
look like a local function call. **REST** models the server as a set of
resources acted on through HTTP verbs.

**How it works.** In **RPC**, the client calls a stub, which marshals a
procedure ID and arguments into a request; the server stub unmarshals,
runs the matching procedure, and marshals the response back. Frameworks:
Protobuf/gRPC, Thrift, Avro. It is behavior-focused — you expose
*actions*. In **REST**, every resource has a URI, you act on it with the
standard verbs, every call is stateless and cacheable, error semantics
ride on status codes, and links drive discoverability (HATEOAS). It is
data-focused — you expose *resources* uniformly.

**When to use / trade-offs.** **RPC** suits internal,
performance-sensitive service-to-service calls where you control both
ends; its costs are tight client-server coupling, a new endpoint per
operation, harder debugging, and less off-the-shelf infrastructure
(e.g. HTTP caching). **REST** suits public APIs and horizontal scaling;
its costs are that non-CRUD or deeply nested operations map awkwardly
onto a few verbs, fetching nested resources can need multiple
round-trips (rough on mobile), and old clients receive every new field
(payload bloat).

**Source.** System Design Primer, *Communication → Remote procedure call
(RPC)*, *Representational state transfer (REST)*.

### WebSockets, SSE, and long polling

**What it is.** Three ways to push server updates to a client without the
client polling on a timer. **Long polling** fakes it over plain HTTP;
**SSE** is a one-way server-to-client stream; **WebSockets** is a
full-duplex channel.

**How it works.**

- **Long polling** — the client sends an HTTP request; the server holds
  it open until it has data or a timeout fires, then responds, and the
  client immediately re-requests. Works on any HTTP/1.1 stack, no
  special support.
- **Server-Sent Events (SSE)** — the client opens one long-lived HTTP
  connection and the server pushes events down it, one way, as they
  occur. Simple to implement server-side.
- **WebSockets** — after an HTTP upgrade handshake, client and server
  share one persistent TCP connection over which either side can send at
  any time (full-duplex), with minimal per-message overhead.

**When to use / trade-offs.** Use **WebSockets** for low-latency,
bidirectional interaction — chat, multiplayer games, collaborative
editing — accepting the extra connection-management complexity. Use
**SSE** for one-way live updates — feeds, notifications, live prices.
Use **long polling** for maximum compatibility, infrequent updates, or
when simplicity beats efficiency; it is the universal fallback but the
least efficient.

**Source.** iamraghuveer, *WebSockets vs SSE vs Long Polling*; RxDB,
*WebSockets vs SSE vs Polling*.

---

## Group 7 — Consistency and availability

The guarantees a distributed system can offer about reading your writes
and staying up — and the theorems that say you cannot have everything.

### Consistency patterns

**What it is.** Three levels of promise about whether a read reflects a
recent write.

**How it works.**

- **Weak consistency** — after a write, reads may or may not see it;
  best-effort. Data missed during a disruption is simply gone. Fits
  real-time media (VoIP, video chat, live games), where a dropped
  moment is not replayed. Example: Memcached.
- **Eventual consistency** — after a write, reads see it *eventually*
  (often within milliseconds); replicas sync asynchronously. Fits
  highly available systems. Examples: DNS, email.
- **Strong consistency** — after a write, reads see it *immediately*;
  replication is synchronous. Fits systems that need transactions.
  Examples: file systems, RDBMSes.

**When to use / trade-offs.** Stronger consistency costs latency and
availability (you must coordinate replicas before answering). Pick the
weakest level your correctness actually needs.

**Source.** System Design Primer, *Consistency patterns*.

### Availability patterns — failover and replication

**What it is.** Two ways to keep serving when a node dies:
**replication** (keep copies, covered above) and **failover** (keep a
standby ready to take over).

**How it works.**

- **Active-passive failover** — the active server handles all traffic
  and exchanges **heartbeats** with a passive standby. If the heartbeat
  stops, the passive takes over the active's IP and starts serving.
  Recovery time depends on whether the standby was already warm (hot)
  or must start cold. Also called master-slave failover.
- **Active-active failover** — both servers handle traffic
  simultaneously; DNS or application logic knows about both. Also called
  master-master failover.

**When to use / trade-offs.** Failover removes single points of failure
but adds hardware and complexity, and risks data loss if the active dies
before replicating to the standby. Active-active also uses capacity you
already paid for, at the cost of coordinating two live nodes.

**Source.** System Design Primer, *Availability patterns → Fail-over*.

### Availability in numbers (the nines)

**What it is.** A way to express and combine uptime as a percentage
("nines"), and to compute the availability of a system from its parts.

**How it works.** Common targets and their allowed downtime:

| Availability | Downtime / year | Downtime / month |
|--------------|-----------------|------------------|
| 99.9% (three 9s) | ~8h 46m     | ~43m             |
| 99.99% (four 9s) | ~52m        | ~4m 23s          |

Components combine two ways:

- **In series** (both must be up): multiply.
  `99.9% × 99.9% ≈ 99.8%` — chaining lowers availability.
- **In parallel** (either suffices): `1 − (1 − A₁)(1 − A₂)`.
  Two 99.9% components in parallel ≈ **99.9999%** — redundancy raises it
  sharply.

**When to use / trade-offs.** Use it to set SLAs and to see why
redundancy pays: a long series of dependencies erodes availability, so
add parallel paths on the critical ones. The catch is that "in parallel"
only helps if the redundant paths truly fail independently.

**Source.** System Design Primer, *Availability in numbers*.

### CAP theorem

**What it is.** In a distributed system you can guarantee at most **two**
of three properties: **Consistency** (every read gets the latest write
or an error), **Availability** (every request gets a non-error
response, not necessarily the latest), and **Partition tolerance** (the
system keeps working despite dropped network messages).

**How it works.** Because real networks *do* partition, partition
tolerance is not optional — so the real choice, *during a partition*, is
between C and A:

- **CP** — on a partition, refuse or time out rather than serve stale
  data. For systems needing atomic reads/writes.
- **AP** — on a partition, keep answering with the most available
  (possibly stale) version, and reconcile writes once the partition
  heals. For systems that can tolerate eventual consistency.

**When to use / trade-offs.** CAP frames the *partition* decision only.
Its weakness: it says nothing about the normal, non-partitioned case,
which is what PACELC fixes.

**Source.** System Design Primer, *CAP theorem*.

### PACELC theorem

**What it is.** An extension of CAP that also covers normal operation:
**if Partition (P)** then choose **Availability or Consistency (A/C)**;
**Else (E)**, when running normally, choose **Latency or Consistency
(L/C)**.

**How it works.** It captures that even with no partition, keeping
replicas strongly consistent costs latency (you must coordinate them
before answering), so systems make a *second* trade even in the common
case. Systems are labelled by both choices: ScyllaDB / Cassandra are
**PA/EL** (available under partition, low-latency otherwise); Google
Spanner is **PC/EC** (consistent in both regimes). Partitions are rare;
the everyday latency-vs-consistency trade is constant, which is why
PACELC is the more practically useful lens.

**When to use / trade-offs.** Use PACELC to reason about a datastore's
*normal-mode* behavior, not just its failure mode. Brief note: it is a
description of trade-offs, not a tuning knob — most stores let you pick
per-operation consistency within their PACELC class.

**Source.** Wikipedia, *PACELC theorem*; ScyllaDB glossary, *PACELC
theorem*.

---

## Group 8 — Reliability and coordination primitives

Cross-cutting mechanisms that keep a distributed system correct under
retries, failures, and skew.

### Rate limiting

**What it is.** Capping how many requests a client may make in a time
window, to protect a service from overload and abuse.

**How it works.** The main algorithms:

- **Fixed window** — a counter per fixed interval; allow until the
  threshold, reset at the boundary. Simplest, but a client timing
  requests around the boundary can push through up to **2×** the rate.
- **Sliding window log** — store a timestamp per request in a sorted
  set and count those inside the trailing window. Exact, but O(n) memory
  per client.
- **Sliding window counter** — approximate the log by weighting the
  previous window's count, giving O(1) memory with small drift
  (Cloudflare measured a ~0.003% wrong-decision rate at scale).
- **Token bucket** — tokens refill at a constant rate into a
  fixed-capacity bucket; each request spends one; an empty bucket
  rejects. Allows controlled **bursts** up to the bucket size while
  bounding the long-run rate.
- **Leaky bucket** — requests queue and drain at a constant rate;
  overflow is dropped. Smooths output into a steady stream regardless of
  input burstiness.

**When to use / trade-offs.** Token bucket is the strong default for
public APIs — predictable sustained rate plus room for real-world
bursts. Choose by burst tolerance (token bucket allows, leaky bucket
smooths), precision (sliding-window counter beats fixed window), and
memory (the log is exact but expensive). In a multi-server deployment
the counter usually lives in a shared store like Redis.

**Source.** GeeksforGeeks, *Rate limiting algorithms*; Arcjet, *Rate
limiting algorithms compared*; Cloudflare sliding-window analysis.

### Idempotency

**What it is.** A property whereby performing an operation many times has
the same effect as performing it once — the foundation of **safe
retries** in a system where messages get duplicated and clients time
out and retry.

**How it works.** For naturally idempotent operations (GET, PUT, DELETE)
you get it for free. For non-idempotent ones (POST — charge a card,
place an order) you add an **idempotency key**: the client generates a
unique ID (e.g. a UUIDv4) for one *logical* operation and sends it,
typically in an `Idempotency-Key` header. The server records the key
with its result; a retry carrying the same key returns the stored
response instead of re-executing. Stripe, for example, stores keys in
Redis with a 24-hour TTL and replays the cached response on a repeat.

**When to use / trade-offs.** Make any mutating operation idempotent
whenever retries are possible — which, with at-least-once queues and
flaky networks, is always. Key design matters: one key per *logical
business operation*, not per HTTP request, or a multi-call workflow
dedupes at the wrong granularity. Cost: storage and lookup for the key
set, and picking a TTL long enough to cover realistic retry windows.

**Source.** AWS Builders' Library, *Making retries safe with idempotent
APIs*; Stripe, *Designing robust and predictable APIs with
idempotency*.

### Consistent hashing

**What it is.** A hashing scheme that maps both data keys and server
nodes onto the same ring, so adding or removing a node moves only a
small fraction of keys — unlike modulo hashing, where changing the node
count remaps almost everything.

**How it works.** Hash each node's identifier and each key onto a circle
(the **hash ring**) with the same hash function (e.g. MD5). A key is
owned by the first node found walking clockwise from the key's position.
Add a node and only the keys between it and its predecessor move; remove
one and only its keys shift to the next node. To keep the load even,
each physical node is placed at many points via **virtual nodes** —
hashing the node ID several times — which smooths distribution and
avoids hotspots; more virtual nodes means a more balanced ring.

**When to use / trade-offs.** The standard technique for sharding and
for distributed caches/DHTs (Cassandra, DynamoDB) where nodes come and
go and you want minimal reshuffling. Costs: more implementation
complexity than modulo, and without enough virtual nodes the ring can
still distribute unevenly.

**Source.** System Design Primer, *Under development → Consistent
hashing*; GeeksforGeeks, *Consistent hashing*; Ably, *Implementing
efficient consistent hashing*.

### Bloom filter

**What it is.** A compact probabilistic set-membership structure that
answers "is this key possibly in the set?" with **no false negatives**
but a tunable rate of **false positives**.

**How it works.** Keep a bit array of size *m* and *k* independent hash
functions. To **add** a key, hash it *k* ways and set those *k* bits. To
**query**, hash it *k* ways: if any of those bits is 0 the key is
**definitely absent**; if all are 1 it is **probably present** (other
keys may have set the same bits — a false positive). It uses far less
memory than storing the keys, at the cost of that small false-positive
rate; standard bloom filters cannot delete safely.

**When to use / trade-offs.** Use it as a cheap gate in front of an
expensive lookup — Bigtable and RocksDB use bloom filters to skip disk
reads for keys that are definitely absent. The trade-off is set by *m*
and *k*: more bits and hashes lower the false-positive rate but cost
memory and compute. A false positive only wastes one real lookup, so it
is safe wherever the backing store is authoritative.

**Source.** ashishps1, *awesome-system-design-resources* → Bloom
Filters; TheCodeForge, *Bloom filter*.

### Quorum

**What it is.** A rule requiring an overlapping majority of replicas to
agree on a read or write, so the system stays consistent without needing
*every* node.

**How it works.** With *N* replicas, require *W* nodes to acknowledge a
write and *R* nodes to answer a read. If **W + R > N**, the read and
write sets must overlap in at least one node, so a read always sees the
latest acknowledged write. A **majority quorum** is `floor(N/2) + 1`.
Consensus protocols (Paxos, Raft, Zab) are all quorum-based.

**When to use / trade-offs.** Tune W and R to trade latency against
consistency: high W with low R favors read speed; the reverse favors
write speed; W + R > N keeps strong consistency. The cost is that every
operation waits on a majority, so a slow or unreachable minority still
lets you proceed but a lost majority halts you.

**Source.** ashishps1, *awesome-system-design-resources*; Singhajit,
*Majority quorum in distributed systems*; Raft paper.

### Leader election and heartbeats

**What it is.** **Leader election** picks one node to coordinate work
(serialize writes, order a log) among peers; **heartbeats** are the
periodic "I'm alive" signals that detect when a node — including the
leader — has failed.

**How it works.** Nodes elect a leader by winning a **majority quorum**
of votes. A monotonic **generation clock** (term / epoch) stamps each
leadership, so a stale leader that comes back cannot corrupt data — its
old term is rejected. The leader sends heartbeats (in Raft, the
`AppendEntries` message) on a constant interval; each follower resets a
timer on receipt, and if the timer expires with no heartbeat, the
follower assumes the leader is gone and starts a new election. etcd (the
control-plane store behind Kubernetes) runs exactly this via Raft.

**When to use / trade-offs.** Needed wherever a distributed system needs
a single coordinator — replicated logs, distributed locks, primary
selection. The cost is the coordination itself: elections take time (a
brief unavailability window during failover), and heartbeat intervals
trade detection speed against false alarms — too short and transient
slowness triggers needless re-elections, too long and failures go
unnoticed.

**Source.** ashishps1, *awesome-system-design-resources* → Heartbeats;
Singhajit, *Leader and followers pattern*; Raft consensus protocol.

---

## Extending this reference

This file covers the core building blocks: estimation, the networking
edge, database scaling, caching, asynchronism, communication protocols,
the consistency/availability theorems, and the reliability primitives.
It is grounded, not exhaustive. Add new blocks the same way: fetch a
grounded source (the System Design Primer for the classics, a focused
web source otherwise), author a faithful entry in our own words using
the four-beat structure (What it is · How it works · When to use /
trade-offs · Source), and file it under the right group. Cross-reference
`architectural-patterns.md` for application-level structure (monolith,
microservices, event-driven, CQRS) rather than duplicating it here.
