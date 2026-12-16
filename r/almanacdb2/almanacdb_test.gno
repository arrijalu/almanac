package almanac_v1

import (
	"chain"
	"chain/banker"
	"strings"
	"testing"
	"time"

	"gno.land/p/dev/almanactypes_v1"
)

// Security-fix tests (16 Dec 2026): creator-only Submit (first-print
// race), CloseSeries refund (no locked series funds).

var (
	creatorAddr  = address("g148esskg7wzxxw6axwv4j5nkgjzdp6v4zmy3pwc")
	attackerAddr = address("g17rgsdnfxzza0sdfsdma37sdwxagsz378833ca4")
)

func setClock(t int64) {
	ctx := testing.GetContext()
	ctx.Time = time.Unix(t, 0)
	testing.SetContext(ctx)
}

func mustPanic(t *testing.T, what string, fn func()) {
	if err := revive(fn); err == nil {
		t.Fatalf("%s: expected panic", what)
	}
}

func TestCreatorOnlySubmitAndCloseRefund(cur realm, t *testing.T) {
	now := int64(1796580000)
	setClock(now)
	obs := now - 3600
	testing.SetRealm(testing.NewUserRealm(creatorAddr))
	testing.SetOriginSend(chain.Coins{{Denom: "ugnot", Amount: 5000000}})
	testing.IssueCoins(realmAddress, chain.Coins{{Denom: "ugnot", Amount: 5000000}})
	Register(cross(cur), "fix-series", "Fix Series", "Test Source",
		"https://example.test/fix", "u", 0, 0, 1500, 3600, 86400)
	testing.SetOriginSend(chain.Coins{})

	// Attacker cannot race the first print or post corrections.
	testing.SetRealm(testing.NewUserRealm(attackerAddr))
	mustPanic(t, "attacker submit", func() {
		Submit(cross(cur), "fix-series", obs, 999, "evil/ref", strings.Repeat("b", 64), 0)
	})
	mustPanic(t, "attacker volunteer", func() {
		SubmitVolunteer(cross(cur), "fix-series", obs, 999, "evil/ref", strings.Repeat("b", 64), 0)
	})
	if _, _, _, ok := GetCanonical("fix-series", obs); ok {
		t.Fatalf("attacker print must not exist")
	}

	// Creator submits; stipend paid from reserve.
	testing.SetRealm(testing.NewUserRealm(creatorAddr))
	id, status := Submit(cross(cur), "fix-series", obs, 500,
		"wsv/kaub/W", strings.Repeat("a", 64), 0)
	if status != almanactypes_v1.StatusInserted || id == 0 {
		t.Fatalf("creator submit = %d %d, want inserted", id, status)
	}
	rb := banker.NewReadonlyBanker()
	before := rb.GetCoin(creatorAddr, "ugnot")

	// Only creator can close; refund = Paid-Claimed = 5,000,000-100,000.
	testing.SetRealm(testing.NewUserRealm(attackerAddr))
	mustPanic(t, "attacker close", func() { CloseSeries(cross(cur), "fix-series") })
	testing.SetRealm(testing.NewUserRealm(creatorAddr))
	refund := CloseSeries(cross(cur), "fix-series")
	if refund != 4900000 {
		t.Fatalf("refund = %d, want 4900000", refund)
	}
	if rb.GetCoin(creatorAddr, "ugnot")-before != 4900000 {
		t.Fatalf("creator balance delta mismatch")
	}
	if !IsClosed("fix-series") {
		t.Fatalf("series must report closed")
	}
	// Canonical reading survives close; writes and double-close panic.
	if v, _, rid, ok := GetCanonical("fix-series", obs); !ok || v != 500 || rid != id {
		t.Fatalf("canonical after close = %d %d %v", v, rid, ok)
	}
	mustPanic(t, "submit after close", func() {
		Submit(cross(cur), "fix-series", obs+3600, 501, "wsv/kaub/W", strings.Repeat("c", 64), 0)
	})
	mustPanic(t, "double close", func() { CloseSeries(cross(cur), "fix-series") })
	// Fund reserve drained.
	_, paid, claimed, _, ok := Fund("fix-series")
	if !ok || paid != claimed {
		t.Fatalf("fund after close paid=%d claimed=%d ok=%v", paid, claimed, ok)
	}
}
