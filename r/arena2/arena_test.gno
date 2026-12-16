package arena

import (
	"chain"
	"chain/banker"
	"strings"
	"testing"
	"time"
)

// Security-fix tests (16 Dec 2026): bond lock vs slash evasion, report
// validation/window, jury party-vote ban, no-show/tie void refunds,
// slash funds exit to honest reporters. State persists across tests in
// one run, so each test uses distinct addresses/series and sets the
// clock explicitly.

var (
	p1 = address("g148esskg7wzxxw6axwv4j5nkgjzdp6v4zmy3pwc")
	p2 = address("g17rgsdnfxzza0sdfsdma37sdwxagsz378833ca4")
	p3 = address("g1akeqsvhucjt8gf5yupyzjxsjd29wv8fayng37c")
	p4 = address("g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5")
	p5 = address("g1skl80cuz8zq3lul9pgz5pc35l2pfzgxgfpsqkx")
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

func fund(amount int64) {
	need := reserved + amount - balance(arenaAddr)
	if need > 0 {
		testing.IssueCoins(arenaAddr, chain.Coins{{Denom: "ugnot", Amount: need}})
	}
}

func bond(cur realm, a address, amount int64) {
	testing.SetRealm(testing.NewUserRealm(a))
	send := chain.Coins{{Denom: "ugnot", Amount: amount}}
	testing.SetOriginSend(send)
	fund(amount)
	RegisterProvider(cross(cur))
	testing.SetOriginSend(chain.Coins{})
}

func balance(a address) int64 {
	return banker.NewReadonlyBanker().GetCoin(a, "ugnot")
}

func digest() string { return strings.Repeat("a", 64) }

func TestSlashExitsAndBondLocked(cur realm, t *testing.T) {
	now := int64(1800000000)
	setClock(now)
	bond(cur, p1, 1000000)
	bond(cur, p2, 1000000)
	bond(cur, p3, 1000000)
	obs := now - 60
	// Validation: bad digest, future obs, ancient obs, bad slug.
	testing.SetRealm(testing.NewUserRealm(p1))
	mustPanic(t, "bad digest", func() { Report(cross(cur), "s1", obs, 100, "sample") })
	mustPanic(t, "future obs", func() { Report(cross(cur), "s1", now+60, 100, digest()) })
	mustPanic(t, "ancient obs", func() { Report(cross(cur), "s1", now-86401, 100, digest()) })
	mustPanic(t, "bad slug", func() { Report(cross(cur), "Bad Slug!", obs, 100, digest()) })

	Report(cross(cur), "s1", obs, 300, digest()) // outlier-to-be
	// Bond evasion: cannot withdraw before finalization.
	mustPanic(t, "withdraw while locked", func() { WithdrawBond(cross(cur)) })
	testing.SetRealm(testing.NewUserRealm(p2))
	Report(cross(cur), "s1", obs, 100, digest())
	testing.SetRealm(testing.NewUserRealm(p3))
	Report(cross(cur), "s1", obs, 101, digest())
	v, n, ok := GetFinal("s1", obs)
	if !ok || v != 101 || n != 3 {
		t.Fatalf("final = %d %d %v, want 101 3 true", v, n, ok)
	}
	if BondOf(p1) != 900000 {
		t.Fatalf("outlier bond = %d, want 900000", BondOf(p1))
	}
	// Slash exited to honest reporters; pool holds nothing.
	if balance(p2) != 50000 || balance(p3) != 50000 {
		t.Fatalf("honest payouts = %d %d, want 50000 50000", balance(p2), balance(p3))
	}
	if SlashPool() != 0 {
		t.Fatalf("slash pool = %d, want 0 (no locked funds)", SlashPool())
	}
	// Fourth report after final panics.
	bond(cur, p4, 1000000)
	testing.SetRealm(testing.NewUserRealm(p4))
	mustPanic(t, "report after final", func() { Report(cross(cur), "s1", obs, 101, digest()) })
	// Still locked at exactly lock expiry; free one second later.
	testing.SetRealm(testing.NewUserRealm(p1))
	setClock(now + reportWindow)
	mustPanic(t, "withdraw at lock expiry", func() { WithdrawBond(cross(cur)) })
	setClock(now + reportWindow + 1)
	if got := WithdrawBond(cross(cur)); got != 900000 {
		t.Fatalf("withdraw = %d, want 900000", got)
	}
}

func TestReportWindowCloses(cur realm, t *testing.T) {
	now := int64(1800100000)
	setClock(now)
	// p4 bonded in previous test; p5 new.
	bond(cur, p5, 1000000)
	obs := now - 60
	testing.SetRealm(testing.NewUserRealm(p4))
	Report(cross(cur), "s2", obs, 100, digest())
	setClock(now + reportWindow + 1)
	testing.SetRealm(testing.NewUserRealm(p5))
	mustPanic(t, "report after window", func() { Report(cross(cur), "s2", obs, 100, digest()) })
	if _, _, ok := GetFinal("s2", obs); ok {
		t.Fatalf("expired observation must not finalize")
	}
}

func assertWith(cur realm, a address, amount int64) int64 {
	testing.SetRealm(testing.NewUserRealm(a))
	send := chain.Coins{{Denom: "ugnot", Amount: amount}}
	testing.SetOriginSend(send)
	fund(amount)
	id := Assert(cross(cur), "claim", "evidence")
	testing.SetOriginSend(chain.Coins{})
	return id
}

func challengeWith(cur realm, a address, id, amount int64) {
	testing.SetRealm(testing.NewUserRealm(a))
	send := chain.Coins{{Denom: "ugnot", Amount: amount}}
	testing.SetOriginSend(send)
	fund(amount)
	Challenge(cross(cur), id)
	testing.SetOriginSend(chain.Coins{})
}

func TestJuryNoShowVoidsAndRefunds(cur realm, t *testing.T) {
	now := int64(1800200000)
	setClock(now)
	// Proposer/challenger hold jury-size bonds: still cannot vote.
	bond(cur, p1, 5000000)
	bond(cur, p2, 5000000)
	id := assertWith(cur, p1, 1000000)
	challengeWith(cur, p2, id, 1000000)
	testing.SetRealm(testing.NewUserRealm(p1))
	mustPanic(t, "proposer vote", func() { Vote(cross(cur), id, true) })
	testing.SetRealm(testing.NewUserRealm(p2))
	mustPanic(t, "challenger vote", func() { Vote(cross(cur), id, false) })
	before1, before2 := balance(p1), balance(p2)
	setClock(now + 2*window)
	Finalize(cross(cur), id)
	status, won, ok := AssertionResult(id)
	if !ok || status != "void" || won {
		t.Fatalf("result = %s %v %v, want void false true", status, won, ok)
	}
	if balance(p1)-before1 != 1000000 || balance(p2)-before2 != 1000000 {
		t.Fatalf("void refunds = %d %d, want 1000000 each",
			balance(p1)-before1, balance(p2)-before2)
	}
	mustPanic(t, "double finalize", func() { Finalize(cross(cur), id) })
}

func TestJuryTieVoidsMajorityPays(cur realm, t *testing.T) {
	now := int64(1800300000)
	setClock(now)
	bond(cur, p3, 5000000)
	bond(cur, p4, 5000000)
	// Tie 1-1 -> void, full refunds.
	id := assertWith(cur, p1, 1000000)
	challengeWith(cur, p2, id, 1000000)
	testing.SetRealm(testing.NewUserRealm(p3))
	Vote(cross(cur), id, true)
	// Juror bond locked through jury window.
	mustPanic(t, "juror withdraw in window", func() { WithdrawBond(cross(cur)) })
	testing.SetRealm(testing.NewUserRealm(p4))
	Vote(cross(cur), id, false)
	before1 := balance(p1)
	setClock(now + 2*window)
	Finalize(cross(cur), id)
	if status, _, _ := AssertionResult(id); status != "void" {
		t.Fatalf("tie status = %s, want void", status)
	}
	if balance(p1)-before1 != 1000000 {
		t.Fatalf("tie refund = %d, want 1000000", balance(p1)-before1)
	}
	// Majority 1-0 -> proposer wins bond + 90% + dust, juror gets 10%.
	now2 := now + 100000
	setClock(now2)
	id2 := assertWith(cur, p1, 1000000)
	challengeWith(cur, p2, id2, 1000000)
	testing.SetRealm(testing.NewUserRealm(p3))
	Vote(cross(cur), id2, true)
	b1, b3 := balance(p1), balance(p3)
	setClock(now2 + 2*window)
	Finalize(cross(cur), id2)
	if status, won, _ := AssertionResult(id2); status != "finalized" || !won {
		t.Fatalf("majority result = %s %v, want finalized true", status, won)
	}
	if balance(p1)-b1 != 1900000 {
		t.Fatalf("winner payout = %d, want 1900000", balance(p1)-b1)
	}
	if balance(p3)-b3 != 100000 {
		t.Fatalf("juror fee = %d, want 100000", balance(p3)-b3)
	}
	if SlashPool() != 0 {
		t.Fatalf("slash pool = %d, want 0", SlashPool())
	}
}
