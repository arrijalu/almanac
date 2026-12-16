// PKGPATH: gno.land/r/dev/watchtower/main

package main

import (
	"chain"
	"strings"
	"testing"
	"time"

	almanac "gno.land/r/dev/almanac_v1"
	"gno.land/r/dev/watchtower_v1"
)

var (
	creator = address("g148esskg7wzxxw6axwv4j5nkgjzdp6v4zmy3pwc")
	keeper  = address("g17rgsdnfxzza0sdfsdma37sdwxagsz378833ca4")
)

func shaOf(c byte) string {
	s := ""
	for i := 0; i < 64; i++ {
		s += string(c)
	}
	return s
}


func main(cur realm) {
	ctx := testing.GetContext()
	ctx.Time = time.Unix(1796580000, 0)
	testing.SetContext(ctx)
	testing.SetHeight(100)
	obs := int64(1796583600)

	almanacAddr := chain.PackageAddress("gno.land/r/dev/almanac_v1")
	testing.SetRealm(testing.NewUserRealm(creator))
	testing.SetOriginSend(chain.Coins{{Denom: "ugnot", Amount: 5000000}})
	testing.IssueCoins(almanacAddr, chain.Coins{{Denom: "ugnot", Amount: 5000000}})
	almanac.Register(cross(cur), "rhine-kaub", "Rhine level at Kaub", "Test Source",
		"https://example.test/rhine-kaub", "cm", 0, 0, 1500, 3600, 86400)
	testing.SetOriginSend(chain.Coins{{Denom: "ugnot", Amount: 5000000}})
	testing.IssueCoins(almanacAddr, chain.Coins{{Denom: "ugnot", Amount: 5000000}})
	almanac.Register(cross(cur), "temp-warsaw", "Warsaw temperature", "Test Source",
		"https://example.test/temp-warsaw", "deciC", 1, -500, 500, 3600, 86400)

	testing.SetRealm(testing.NewUserRealm(creator))
	testing.SetOriginSend(chain.Coins{})
	w1 := watchtower_v1.Open(cross(cur), "rhine-kaub", obs, 200, true)
	w2 := watchtower_v1.Open(cross(cur), "temp-warsaw", obs, 0, false)
	println("watches:", w1, w2, watchtower_v1.WatchCount())
	println("pending before reading:", watchtower_v1.IsResolved(w1))

	ctx.Time = time.Unix(obs+600, 0)
	testing.SetContext(ctx)
	testing.SetHeight(200)
	testing.SetRealm(testing.NewUserRealm(creator))
	idA, stA := almanac.Submit(cross(cur), "rhine-kaub", obs, 214, "wsv/kaub", shaOf('a'), 0)
	idB, stB := almanac.Submit(cross(cur), "temp-warsaw", obs, -30, "metar/epwa", shaOf('b'), 0)
	println("submits:", idA, stA, idB, stB)

	testing.SetRealm(testing.NewUserRealm(creator))
	println("resolve kaub >=200:", watchtower_v1.Resolve(cross(cur), w1))
	println("resolve warsaw <=0:", watchtower_v1.Resolve(cross(cur), w2))
	s, o, th, al, rid, val, met := watchtower_v1.ReceiptOf(w1)
	println("receipt w1:", s, o, th, al, rid, val, met)

	// Correction lands later; receipt must not move.
	testing.SetRealm(testing.NewUserRealm(creator))
	idC, stC := almanac.Submit(cross(cur), "rhine-kaub", obs, 190, "wsv/kaub/corr", shaOf('c'), idA)
	println("correction:", idC, stC)
	cv, _, crid, cok := almanac.GetCanonical("rhine-kaub", obs)
	println("canonical still first print:", cv, crid, cok)
	testing.SetRealm(testing.NewUserRealm(creator))
	println("re-resolve unchanged:", watchtower_v1.Resolve(cross(cur), w1))
	_, _, _, _, rid2, val2, met2 := watchtower_v1.ReceiptOf(w1)
	println("receipt pinned:", rid2, val2, met2)
	println("render has watchtower:", strings.Contains(watchtower_v1.Render(""), "Watchtower"))
	println("render has receipt:", strings.Contains(watchtower_v1.Render(""), "record #"))
}

// Output:
// watches: 1 2 2
// pending before reading: false
// submits: 1 1 2 1
// resolve kaub >=200: true
// resolve warsaw <=0: true
// receipt w1: rhine-kaub 1796583600 200 true 1 214 true
// correction: 3 1
// canonical still first print: 214 1 true
// re-resolve unchanged: true
// receipt pinned: 1 214 true
// render has watchtower: true
// render has receipt: true
