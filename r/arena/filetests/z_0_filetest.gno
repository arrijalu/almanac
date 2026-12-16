// PKGPATH: gno.land/r/dev/arena/main

package main

import (
	"chain"
	"testing"

	arena "gno.land/r/dev/arena"
)

func main(cur realm) {
	addr := chain.PackageAddress("gno.land/r/dev/arena")
	providers := []address{
		address("g148esskg7wzxxw6axwv4j5nkgjzdp6v4zmy3pwc"),
		address("g17rgsdnfxzza0sdfsdma37sdwxagsz378833ca4"),
		address("g1akeqsvhucjt8gf5yupyzjxsjd29wv8fayng37c"),
	}
	values := []int64{300, 100, 101}
	for i, a := range providers {
		testing.SetRealm(testing.NewUserRealm(a))
		send := chain.Coins{{Denom: "ugnot", Amount: 1000000}}
		testing.SetOriginSend(send)
		testing.IssueCoins(addr, send)
		arena.RegisterProvider(cross(cur))
		println("registered:", arena.BondOf(a))
		testing.SetOriginSend(chain.Coins{})
		arena.Report(cross(cur), "price", 1, values[i], "sample")
	}
	v, n, ok := arena.GetFinal("price", 1)
	println("final:", v, n, ok)
	println("reports:", arena.ReportCount("price", 1))
	println("bonds:", arena.BondOf(providers[0]), arena.BondOf(providers[1]), arena.BondOf(providers[2]))
	println("pool:", arena.SlashPool())
}

// Output:
// registered: 1000000
// registered: 1000000
// registered: 1000000
// final: 101 3 true
// reports: 3
// bonds: 900000 1000000 1000000
// pool: 100000
