# Incremental replication

Each recipient has an `Observer`, a server-side `Feed` and a receiving `Replica`. Start all
three empty. The [session example](../examples/session/main.blood) joins them in memory.
A real application supplies its ordered queue, serialization, connection and session identity.
No socket, clock or thread is needed by these types.

## Server

1. Sample the observer after updating the grid. Give `feed.plan(observer, options)` a
   `Replication` with the current tick. Optional fields are `budget` in change records,
   `lod` and `selected`. Ticks should increase monotonically. A zero budget pauses the feed.
2. On `.Some(sequence)`, read `feed.changes()`. This slice borrows the current proposal.
   Encode or copy the **whole batch**, including its sequence number, before reusing the feed.
3. When an ordered queue has accepted responsibility for delivering every record, call
   `feed.commit()`. It returns false for an empty batch. The feed advances its baseline
   and its sequence only on commit. Do this once per accepted batch.
4. If the queue accepted nothing, call `feed.discard()`, or simply plan again. Changes are
   recomputed against the last committed projection. A movement can be replaced by a newer
   movement. An arrival followed by departure before delivery can disappear entirely.
   Each feed supports one outstanding proposal. A later plan replaces it.

`.None` means there is no batch now. It can mean nothing changed, the budget was zero,
a change is waiting for its distance interval, or the sequence has reached `u64.MAX`.
A fresh stream is needed after sequence exhaustion. A committed sequence starts at one.

A `Change` has one of three forms.

| Change | Recipient action |
| --- | --- |
| `.Exit(entity)` | Remove the matching generation. |
| `.Enter(snapshot)` | Install the entity, space, position, revision and detail level. |
| `.Update { entity, patch }` | Replace only the provided position, revision and detail fields. |

The server keeps layer masks private. A revision is an application-supplied change token.
Attach any associated payload in your own schema or use the revision to fetch it. For
events that **must** arrive individually, such as a transaction, use a separate event
stream. This feed represents the latest state at the time of a proposal.

## Priority and rate

Exits precede entries, including recycling an index or moving the same entity across spaces.
Each batch orders exits by identity. If the budget fills, later batches retire the remaining
indices. Entries and detail transitions bypass distance throttling. Other movement and revision
changes can be sent on the [scheduled tick](scheduling.md) or after a whole period has
elapsed since the last accepted snapshot of that entity. The latter rule allows catch-up
after a missed tick. Repeated idle states generate no records.

A selected entity in strict range gets full detail. If it has a change, the planner can
reserve a slot for it. Ordinary work rotates through indices. With only one slot after
exits, a priority send gives other entities the next turn. Changing the selection cannot
remove the new target from that ordinary turn. An entity in the retention band gets no
selection boost. Under constant overload, a changing set of exits can consume the whole
budget. The application must provision a sustainable queue and monitor delay.

## Receiver

Call `replica.apply(sequence, changes)` on a complete, validated application message.
Inspect `replica.find(key)`, `replica.len()` or `replica.sequence()` after application.
Only `.Applied` modifies the public state. The receiver stages changes by index so a
malformed suffix cannot leave a partially installed batch.

| Result | Meaning |
| --- | --- |
| `.Applied` | All changes applied. |
| `.Stale` | The sequence has already passed. Ignore the batch. |
| `.Gap` | An earlier batch is missing. Supply it first or start a fresh stream. |
| `.Invalid` | Zero sequence, empty batch or inconsistent changes such as an absent update or occupied entry. |

The application must enforce its own input limits, validate identities and authorize data.
A projection is never evidence that a command or a target is valid in the source world.

## TCP and WebSocket

Use a reliable ordered channel per recipient. For TCP, delimit batches in your application
protocol and buffer partial reads until the full batch is present. For WebSocket, one
application message can carry a batch. Preserve both 32-bit identity parts and all 64 bits
of sequences and revisions. Use a lossless representation on JavaScript hosts. Encoding,
message size limits, retries, authentication and transport backpressure belong to the host.

A short write can leave a partial message on the connection. Finish that message before
advancing the stream or abandon the connection. Never replace a partly transmitted batch
with another batch under the same sequence. If delivery becomes uncertain, discard any
old queued messages and create a fresh feed **and** replica in a new session. The next
plan sends fresh entries. Isolate old-session traffic because sequence numbers restart.

## Cost and tests

For V visible members and B confirmed records, a plan examines at most B records using
binary searches in the sorted view and visits at most V members for ordinary changes.
It stops collecting exits once the budget fills and sorts only those E exits. Expected
work is O(B log(V + 1) + B + V + E log(E + 1)). A budget bounds the proposed records,
not total CPU time. The server stores its baseline and reusable proposal per recipient.
The receiver stores one snapshot per known index and stages at most the distinct indices
in the current batch. Containers can retain capacity from larger earlier batches.

The [delivery test](../pkg/bworld-sim/delivery_tests.blood) uses five recipients with
different budgets, delayed consumption, duplicates, gaps, refusals and a reconnect. It
then freezes movement, drains pending work and checks each applied state against the
authoritative view. The test uses no transport.
