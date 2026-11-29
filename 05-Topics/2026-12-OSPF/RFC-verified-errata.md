# OSPF 相关 RFC — Verified Errata 汇总

> 数据来源：[RFC Editor 官方 errata 数据库](https://www.rfc-editor.org/errata.json)，抓取于 2026-11-29。
> 
> **重要**：RFC 正文发布后不可变（immutable），errata **不会**合并进原文。Verified 表示该勘误已被官方确认，阅读 RFC 时应与原文**对照使用**。
> 
> 本文件仅收录状态为 **Verified** 的条目；Reported / Held for Document Update / Rejected 未收录。

## 总览

| RFC | 标题 | Verified 条数 | 全部 errata |
|---|---|---:|---:|
| [RFC 2328](https://www.rfc-editor.org/rfc/rfc2328.html) | OSPF Version 2 | 11 | 29 |
| [RFC 5340](https://www.rfc-editor.org/rfc/rfc5340.html) | OSPF for IPv6 | 5 | 9 |
| [RFC 5709](https://www.rfc-editor.org/rfc/rfc5709.html) | OSPFv2 HMAC-SHA Cryptographic Authentication | 0 | 2 |
| [RFC 6549](https://www.rfc-editor.org/rfc/rfc6549.html) | OSPFv2 Multi-Instance Extensions | 1 | 1 |
| [RFC 6845](https://www.rfc-editor.org/rfc/rfc6845.html) | OSPF Hybrid Broadcast and Point-to-Multipoint Interface Type | 0 | 0 |
| [RFC 6860](https://www.rfc-editor.org/rfc/rfc6860.html) | Hiding Transit-Only Networks in OSPF | 1 | 1 |
| [RFC 7474](https://www.rfc-editor.org/rfc/rfc7474.html) | Security Extension for OSPFv2 When Using Manual Key Management | 0 | 0 |
| [RFC 7503](https://www.rfc-editor.org/rfc/rfc7503.html) | OSPFv3 Autoconfiguration | 0 | 0 |
| [RFC 8042](https://www.rfc-editor.org/rfc/rfc8042.html) | OSPF Two-Part Metric | 0 | 0 |
| [RFC 8362](https://www.rfc-editor.org/rfc/rfc8362.html) | OSPFv3 Link State Advertisement (LSA) Extensibility | 0 | 0 |
| [RFC 9355](https://www.rfc-editor.org/rfc/rfc9355.html) | OSPF Bidirectional Forwarding Detection (BFD) Strict-Mode | 0 | 0 |
| [RFC 9454](https://www.rfc-editor.org/rfc/rfc9454.html) | Update to OSPF Terminology | 0 | 0 |

---

## RFC 2328 — OSPF Version 2

共 11 条 Verified errata。

### EID 2953 · Technical · Section 3.4

[Errata 详情页](https://www.rfc-editor.org/errata/eid2953)

**原文（Original Text）**

```
                   Destination   RT3 adv.   RT4 adv.
                   _________________________________
                   Ia,Ib         20         27
                   N6            16         15
                   N7            20         19
                   N8            18         18
                   N9-N11,H1     29         36
                   _________________________________
                   RT5           14         8
                   RT7           20         14

              Table 6: Destinations advertised into Area 1
                        by Routers RT3 and RT4.
```

**更正（Corrected Text）**

```
                   Destination   RT3 adv.   RT4 adv.
                   _________________________________
                   Ia,Ib         20         27
                   N6            16         15
                   N7            20         19
                   N8            18         25
                   N9-N11,H1     29         36
                   _________________________________
                   RT5           14         8
                   RT7           20         14

              Table 6: Destinations advertised into Area 1
                        by Routers RT3 and RT4.
```

**说明（Notes）**：The distance from RT4 to N8 should be changed from 18 to 25.  Unless there is a virtual link between RT7 and RT10, the shortest path from RT4 to N8 is 25, not 18.  Although a virtual link from RT7 and RT10 is discussed in the last paragraph of Section 3.4, it is not assume part of the network design.  Moreover, this change is needed to make the N9-N11,H1 row consistent with the N8 row, as each entry in the N9-N11,H1 row must be 11 greater than the same-column entry in the N8 row.

**提交**：Joel Gannett · 2011-08-31

### EID 3734 · Editorial · Section 8.2

[Errata 详情页](https://www.rfc-editor.org/errata/eid3734)

**原文（Original Text）**

```
            The AuType specified in the packet must match the AuType
            specified for the associated area.
```

**更正（Corrected Text）**

```
            The AuType specified in the packet must match the AuType
            specified for the associated interface.
```

**说明（Notes）**：In OSPFv2, authentication is configured per interface and not per area.
    Appendix D clarifies this: "The authentication type is configurable on a per-interface
    (or equivalently, on a per-network/subnet) basis."

**提交**：Ramakrishna DTV · 2013-09-23

### EID 3746 · Technical · Section GLOBAL

[Errata 详情页](https://www.rfc-editor.org/errata/eid3746)

**原文（Original Text）**

```
*. Section 3.3. (Classification of routers) says:

        AS boundary routers
            A router that exchanges routing information with routers
            belonging to other Autonomous Systems.  Such a router
            advertises AS external routing information throughout the
            Autonomous System.  The paths to each AS boundary router are
            known by every router in the AS.  This classification is
            completely independent of the previous classifications: AS
            boundary routers may be internal or area border routers, and
            may or may not participate in the backbone.

*. Section 10.6 (Receiving Database Description Packets) says:

	      When the router accepts a received Database Description Packet
        as the next in sequence the packet contents are processed as
        follows.  For each LSA listed, the LSA's LS type is checked for
        validity.  If the LS type is unknown (e.g., not one of the LS
        types 1-5 defined by this specification), or if this is an AS-
        external-LSA (LS type = 5) and the neighbor is associated with a
        stub area, generate the neighbor event SeqNumberMismatch and
        stop processing the packet.

*. Section 13. (The Flooding Procedure) says:

    (3) Else if this is an AS-external-LSA (LS type = 5), and the area
        has been configured as a stub area, discard the LSA and get the
        next one from the Link State Update Packet.  AS-external-LSAs
        are not flooded into/throughout stub areas (see Section 3.6).

    (4) Else if the LSA's LS age is equal to MaxAge, and there is
        currently no instance of the LSA in the router's link state
        database, and none of router's neighbors are in states Exchange
```

**更正（Corrected Text）**

```
*. Section 3.3. (Classification of routers) should say:

        AS boundary routers
            A router that exchanges routing information with routers
            belonging to other Autonomous Systems.  Such a router
            advertises AS external routing information throughout the
            Autonomous System.  The paths to each AS boundary router are
            known by every router in the AS (except stub areas).  This
            classification is
            completely independent of the previous classifications: AS
            boundary routers may be internal or area border routers, and
            may or may not participate in the backbone.

*. Section 10.6 (Receiving Database Description Packets) should say:

	      When the router accepts a received Database Description Packet
        as the next in sequence the packet contents are processed as
        follows.  For each LSA listed, the LSA's LS type is checked for
        validity.  If the LS type is unknown (e.g., not one of the LS
        types 1-5 defined by this specification), or if this is an AS-
        external-LSA (LS type = 5) and the neighbor is associated with a
        stub area, or if this is a type-4 summary LSA and the neighbor
		is associated with a stub area, generate the neighbor event
        SeqNumberMismatch and stop processing the packet.

*. Section 13. (The Flooding Procedure) should say:

There should be an additional step in between steps 3 and 4  in
Section 13. The additional step below is denoted 3.5:

    (3) Else if this is an AS-external-LSA (LS type = 5), and the area
        has been configured as a stub area, discard the LSA and get the
        next one from the Link State Update Packet.  AS-external-LSAs
        are not flooded into/throughout stub areas (see Section 3.6).

    (3.5) Else if this is a type-4 Summary LSA (LS type = 4), and the
        area has been configured as a stub area, discard the LSA and get
        the next one from the Link State Update Packet.  Type-4 Summary
        LSAs are not flooded into/throughout stub areas.

    (4) Else if the LSA's LS age is equal to MaxAge, and there is
        currently no instance of the LSA in the router's link state
        database, and none of router's neighbors are in states Exchange
```

**说明（Notes）**：This whole note is regarding stub areas.

RFC 2328 is already consistent with respect to AS-external-LSAs
(LS type =5). The RFC explicitly indicates that they should be neither
sent nor received in stub areas.

But RFC 2328 seems to have some omissions with respect to type-4
Summary LSA (LS type = 4). The RFC explicitly indicates that these
LSAs should never be sent in stub areas. But it does not mention what
should be done if these LSAs are received in stub areas.

The above updates try to remedy this omission.

If the neighbor is associated with a stub area, then we should never
receive a type-4 summary LSA from that neighbor. Here are the relevant
quotes from the RFC:

Section 12.4.3.1.(Originating summary-LSAs into stub areas):

              "As specified in Section 12.4.3, Type 4 summary-LSAs
               (ASBR-summary-LSAs) are never originated into stub
               areas."

Section 4.2. (AS external routes):

        "To utilize external routing information, the path to all routers
        advertising external information must be known throughout the AS
        (excepting the stub areas).  For that reason, the locations of
        these AS boundary routers are summarized by the (non-stub) area
        border routers."


This is an omission from RFC 2328. 

http://www.ietf.org/mail-archive/web/ospf/current/msg06720.html

**提交**：Ramakrishna DTV · 2013-10-09

### EID 3974 · Technical · Section 13

[Errata 详情页](https://www.rfc-editor.org/errata/eid3974)

**原文（Original Text）**

```
    (6) Else, if there is an instance of the LSA on the sending
        neighbor's Link state request list, an error has occurred in the
        Database Exchange process.  In this case, restart the Database
        Exchange process by generating the neighbor event BadLSReq for
        the sending neighbor and stop processing the Link State Update
        packet.

    (7) Else, if the received LSA is the same instance as the database
        copy (i.e., neither one is more recent) the following two steps
        should be performed:

        (a) If the LSA is listed in the Link state retransmission list
            for the receiving adjacency, the router itself is expecting
            an acknowledgment for this LSA.  The router should treat the
            received LSA as an acknowledgment by removing the LSA from
            the Link state retransmission list.  This is termed an
            "implied acknowledgment".  Its occurrence should be noted
            for later use by the acknowledgment process (Section 13.5).

        (b) Possibly acknowledge the receipt of the LSA by sending a
            Link State Acknowledgment packet back out the receiving
            interface.  This is explained below in Section 13.5.
```

**更正（Corrected Text）**

```
    (6) Else, if the received LSA is the same instance as the database
        copy (i.e., neither one is more recent) the following two steps
        should be performed:

        (a) If the LSA is listed in the Link state retransmission list
            for the receiving adjacency, the router itself is expecting
            an acknowledgment for this LSA.  The router should treat the
            received LSA as an acknowledgment by removing the LSA from
            the Link state retransmission list.  This is termed an
            "implied acknowledgment".  Its occurrence should be noted
            for later use by the acknowledgment process (Section 13.5).

        (b) Possibly acknowledge the receipt of the LSA by sending a
            Link State Acknowledgment packet back out the receiving
            interface.  This is explained below in Section 13.5.

    (7) Else, if there is an instance of the LSA on the sending
        neighbor's Link state request list, an error has occurred in the
        Database Exchange process.  In this case, restart the Database
        Exchange process by generating the neighbor event BadLSReq for
        the sending neighbor and stop processing the Link State Update
        packet.
```

**说明（Notes）**：The problem arises when the routing domain has two instances of LSA 
with the same sequence number and the same checksum,
but with an age difference bigger than MaxAgeDiff.

The above could take place in multiple scenarios. Here are two examples:

1) There is a demand circuit somewhere in the routing domain
2) The router lost its ASBR status and therefore flushed the self-originated Type 5 LSAs
   but later on gained the ASBR status back and re-originated Type 5.    
   If the network was partitioned, each partition can have two instances of LSA
   with an age difference bigger than MaxAgeDiff.
   
The two instances of LSA can temporarily prevent the adjacency formation. 
   
Consider the example below:


Topology
========


RT1 ----- RT2

Initial state:
==============
The physical link between RT1 and R2 just came up 
The routers are about to form ospf adjacency.

Initial link-state databases:
=============================
R1 ospf database has          LSA 10.0.0.1 age 910 seq # 0x80000001 
R2 ospf database has the same LSA 10.0.0.1 age   9 seq # 0x80000001

RT1 Event Sequence:
===============

RT1 is starting to form adjacency with RT2. 

1) During the Database Exchange, RT2's LSA instance is more recent because of more than 900 (MaxAgeDiff) seconds age difference (section 13.1 of RFC 2328).
2) So RT1 requests the LSA
3) RT2 sends the LSA after incrementing the age by 1 (InfTransDelay).
4) When the LSA instance arrives to RT1, it is identical (the difference is exactly 900 seconds now).

So RT1 aborts Loading according to step (6) of section 13.


Solution:
=========

Swap steps (6) and (7) of section 13.

Acee Lindem adds:
"This situation comes into play when a router views an LSA as being
more recent when the LSA is requested (via Link-State Request) but as the
same instance when the LSA is actually received."

**提交**：Mike Dubrovsky · 2014-04-24

### EID 4022 · Technical · Section 10.5

[Errata 详情页](https://www.rfc-editor.org/errata/eid4022)

**原文（Original Text）**

```
When receiving an Hello Packet from a neighbor on a broadcast,
Point-to-MultiPoint or NBMA network, set the neighbor
structure's Neighbor ID equal to the Router ID found in the
packet's OSPF header. For these network types, the neighbor
structure's Router Priority field, Neighbor's Designated Router
field, and Neighbor's Backup Designated Router field are also
set equal to the corresponding fields found in the received
Hello Packet; changes in these fields should be noted for
possible use in the steps below. When receiving an Hello on a
point-to-point network (but not on a virtual link) set the
neighbor structure's Neighbor IP address to the packet's IP
source address.
```

**更正（Corrected Text）**

```
When receiving an Hello Packet from a neighbor on a broadcast,
Point-to-MultiPoint or NBMA network, set the neighbor
structure's Neighbor ID equal to the Router ID found in the
packet's OSPF header. For broadcast and NBMA network types, the neighbor
structure's Router Priority field, Neighbor's Designated Router
field, and Neighbor's Backup Designated Router field are also
set equal to the corresponding fields found in the received
Hello Packet; changes in these fields should be noted for
possible use in the steps below. When receiving an Hello on a
point-to-point network (but not on a virtual link) set the
neighbor structure's Neighbor IP address to the packet's IP
source address.
```

**说明（Notes）**：This is unnecessary in case of Point-to-MultiPoint network type to hold neighbor's Router Priority, DR, and BDR values.

**提交**：Alexander Okonnikov · 2014-06-23

### EID 4023 · Editorial · Section 12.4.1

[Errata 详情页](https://www.rfc-editor.org/errata/eid4023)

**原文（Original Text）**

```
o Otherwise, the link descriptions added to the router-LSA
depend on the OSPF interface type. Link descriptions
used for point-to-point interfaces are specified in
Section 12.4.1.1, for virtual links in Section 12.4.1.2,
for broadcast and NBMA interfaces in 12.4.1.3, and for
Point-to-MultiPoint interfaces in 12.4.1.4.
```

**更正（Corrected Text）**

```
o Otherwise, the link descriptions added to the router-LSA
depend on the OSPF interface type. Link descriptions
used for point-to-point interfaces are specified in
Section 12.4.1.1, for broadcast and NBMA interfaces in 12.4.1.2,
for virtual links in Section 12.4.1.3, and for 
Point-to-MultiPoint interfaces in 12.4.1.4.
```

**说明（Notes）**：Incorrect references.

**提交**：Alexander Okonnikov · 2014-06-24

### EID 4330 · Editorial · Section 3.4

[Errata 详情页](https://www.rfc-editor.org/errata/eid4330)

**原文（Original Text）**

```
        The link-state database for the backbone is shown in Figure 8.
        The set of routers pictured are the backbone routers.  Router
        RT11 is a backbone router because it belongs to two areas.  In
        order to make the backbone connected, a virtual link has been
        configured between Routers R10 and R11.
```

**更正（Corrected Text）**

```
        The link-state database for the backbone is shown in Figure 8.
        The set of routers pictured are the backbone routers.  Router
        RT11 is a backbone router because it belongs to two areas.  In
        order to make the backbone connected, a virtual link has been
        configured between Routers RT10 and RT11.
```

**说明（Notes）**：s/R10/RT10
s/R11/RT11

**提交**：Ramakrishna Rao DTV · 2015-04-08

### EID 5041 · Editorial · Section 10.2

[Errata 详情页](https://www.rfc-editor.org/errata/eid5041)

**原文（Original Text）**

```
1-Way
    An Hello packet has been received from the neighbor, in
    which the router is not mentioned.  This indicates that
    communication with the neighbor is not bidirectional.
```

**更正（Corrected Text）**

```
1-WayReceived
    An Hello packet has been received from the neighbor, in
    which the router is not mentioned.  This indicates that
    communication with the neighbor is not bidirectional.
```

**说明（Notes）**：RFC2328 defines The Neighbor state machine and it's states. One of the states is defined/named as 1-WayReceived ([Page 95] 10.3.).
1-WayReceived is also mentioned on page 84 and 98.

Pages 85 and 88 use event 1Way which should be renamed to 1-WayReceived for consistency with definition of the state.

[Page 85]
Event 1-Way forces Init state,


[Page 88]
10.2.  Events causing neighbor state changes 
1-Way
    An Hello packet has been received from the neighbor, in
    which the router is not mentioned.  This indicates that
    communication with the neighbor is not bidirectional.

On p. 85 after Figure 13, it says "Figure 13: Neighbor state changes (Database Exchange)
 ....
                Event 1-Way forces Init state,
 "
and Event 1-Way should be replaced with 1-WayReceived

**提交**：Adam Augustyn · 2017-06-13

### EID 6679 · Editorial · Section 3.4

[Errata 详情页](https://www.rfc-editor.org/errata/eid6679)

**原文（Original Text）**

```
        The area border routers RT3, RT4, RT7, RT10 and RT11 condense
        the routing information of their attached non-backbone areas for
        distribution via the backbone; these are the dashed stubs that
        appear in Figure 8.  Remember that the third area has been
        configured to condense Networks N9-N11 and Host H1 into a single
        route.  This yields a single dashed line for networks N9-N11 and
        Host H1 in Figure 8.  Routers RT5 and RT7 are AS boundary
        routers; their externally derived information also appears on
        the graph in Figure 8 as stubs.

```

**更正（Corrected Text）**

```
        The area border routers RT3, RT4, RT7, RT10 and RT11 condense
        the routing information of their attached non-backbone areas for
        distribution via the backbone; these are the dashed stubs that
        appear in Figure 6.  Remember that the third area has been
        configured to condense Networks N9-N11 and Host H1 into a single
        route.  This yields a single dashed line for networks N9-N11 and
        Host H1 in Figure 8.  Routers RT5 and RT7 are AS boundary
        routers; their externally derived information also appears on
        the graph in Figure 8 as stubs.

```

**说明（Notes）**：Incorrect figure number (8 instead 6).

**提交**：Nikolai Malykh · 2021-09-07

### EID 7112 · Editorial · Section 10.2

[Errata 详情页](https://www.rfc-editor.org/errata/eid7112)

**原文（Original Text）**

```
        NegotiationDone
            The Master/Slave relationship has been negotiated, and DD
            sequence numbers have been exchanged.  This signals the
            start of the sending/receiving of Database Description
            packets.  For more information on the generation of this
            event, consult Section 10.8.
```

**更正（Corrected Text）**

```
        NegotiationDone
            The Master/Slave relationship has been negotiated, and DD
            sequence numbers have been exchanged.  This signals the
            start of the sending/receiving of Database Description
            packets.  For more information on the generation of this
            event, consult Section 10.6.
```

**说明（Notes）**：The generation of the NegotiationDone event is specified in Section 10.6 (not Section 10.8).

(Also discussed at https://mailarchive.ietf.org/arch/msg/lsr/NZMWapi62sJuExnBZFBBMdW169k/)

**提交**：Renato Westphal · 2022-09-01

### EID 7756 · Editorial · Section A.4.5

[Errata 详情页](https://www.rfc-editor.org/errata/eid7756)

**原文（Original Text）**

```
    AS-external-LSAs are the Type 5 LSAs.  These LSAs are originated by
    AS boundary routers, and describe destinations external to the AS.
    For details concerning the construction of AS-external-LSAs, see
    Section 12.4.3.
```

**更正（Corrected Text）**

```
    AS-external-LSAs are the Type 5 LSAs.  These LSAs are originated by
    AS boundary routers, and describe destinations external to the AS.
    For details concerning the construction of AS-external-LSAs, see
    Section 12.4.4.
```

**说明（Notes）**：Incorrect references. Construction of AS-external-LSAs explained in Section 12.4.4. Not in 12.4.

(See also https://mailarchive.ietf.org/arch/msg/lsr/OiOvEPM2W-Mwd_QgbmJASg8bDOI/)

**提交**：Lokesh Venkata Kumar Chakka · 2024-01-11

---

## RFC 5340 — OSPF for IPv6

共 5 条 Verified errata。

### EID 2078 · Technical · Section 4.8.1

[Errata 详情页](https://www.rfc-editor.org/errata/eid2078)

**原文（Original Text）**

```
   o  In Step 2, when a router Vertex V has just been added to the
      shortest-path tree, there may be multiple LSAs associated with the
      router.  All router-LSAs with the Advertising Router set to V's
      OSPF Router ID MUST be processed as an aggregate, treating them as
      fragments of a single large router-LSA.  The Options field and the




Coltun, et al.              Standards Track                    [Page 45]
^L
RFC 5340                     OSPF for IPv6                     July 2008


      router type bits (bits Nt, V, E, and B) should always be taken
      from the router-LSA with the smallest Link State ID.

   o  Step 2a is not needed in IPv6, as there are no longer stub network
      links in router-LSAs.

   o  In Step 2b, if W is a router and the router-LSA V6-bit or R-bit is
      not set in the LSA options, the transit link W is ignored and V's
      next link is examined.

```

**更正（Corrected Text）**

```
   o  In Step 2, when a router Vertex V other than the root (which is
      the router doing the calculation) has just been added to the
      shortest-path tree and the router-LSA R-bit is not set in the
      LSA options, Vertex V's links are ignored and the next vertex on
      the candidate list should be examined as described in Step 3.



Coltun, et al.              Standards Track                    [Page 45]
^L
RFC 5340                     OSPF for IPv6                     July 2008


   o  Also In Step 2, when a router Vertex V has just been added to the
      shortest-path tree, there may be multiple LSAs associated with the
      router.  All router-LSAs with the Advertising Router set to V's
      OSPF Router ID MUST be processed as an aggregate, treating them as
      fragments of a single large router-LSA.  The Options field and the
      router type bits (bits Nt, V, E, and B) should always be taken
      from the router-LSA with the smallest Link State ID.

   o  Step 2a is not needed in IPv6, as there are no longer stub network
      links in router-LSAs.

   o  In Step 2b, if W is a router and the router-LSA V6-bit is not set
      in the LSA options, the transit link to W is ignored and V's next
      link is examined.
```

**说明（Notes）**：This change corrects errata 2046 described below: 

This change reflects the fact that the R-bit and the V6-bit should not be    handled identically. The R-bit allows the router to participate in the IPv6 unicast topology but does not allow transit traffic. The V6-bit doesn't allow either. This problem was pointed out by Balaji Ganesh.

Michael Barnes brought up the fact that the R-Bit should be ignored in the Router-LSA for the calculating router. This errata fixes this omission in the first paragraph of the corrected text.

**提交**：Acee Lindem · 2010-03-17

### EID 3350 · Technical · Section 2.7

[Errata 详情页](https://www.rfc-editor.org/errata/eid3350)

**原文（Original Text）**

```
   o  Two Options bits, the "R-bit" and the "V6-bit", have been added to
      the Options field for processing router-LSAs during the SPF
      calculation (see Appendix A.2).  If the "R-bit" is clear, an OSPF
      speaker can participate in OSPF topology distribution without
      being used to forward transit traffic; this can be used in multi-
      homed hosts that want to participate in the routing protocol.  The
      V6-bit specializes the R-bit; if the V6-bit is clear, an OSPF
      speaker can participate in OSPF topology distribution without
      being used to forward IPv6 datagrams.  If the R-bit is set and the
      V6-bit is clear, IPv6 datagrams are not forwarded but datagrams
      belonging to another protocol family may be forwarded.
```

**更正（Corrected Text）**

```
   o  Two Options bits, the "R-bit" and the "V6-bit", have been added to
      the Options field for processing router-LSAs during the SPF
      calculation (see Appendix A.2).  If the "R-bit" is clear, an OSPF
      speaker can participate in OSPF topology distribution without
      being used to forward transit traffic; this can be used in multi-
      homed hosts that want to participate in the routing protocol. An
      Area Border Router MUST advertise a consistent R-bit setting in
      its self-originated router-LSAs for all attached areas. 
      The V6-bit specializes the R-bit; if the V6-bit is clear, an OSPF
      speaker can participate in OSPF topology distribution without
      being used to forward IPv6 datagrams.  If the R-bit is set and the
      V6-bit is clear, IPv6 datagrams are not forwarded but datagrams
      belonging to another protocol family may be forwarded.
```

**说明（Notes）**：This addresses a corner case.

**提交**：Michael Barnes · 2012-09-12

### EID 3351 · Technical · Section 4.4.3.4

[Errata 详情页](https://www.rfc-editor.org/errata/eid3351)

**原文（Original Text）**

```
   o  Link-local addresses MUST never be advertised in inter-area-
      prefix-LSAs.
```

**更正（Corrected Text）**

```
   o  Link-local addresses MUST never be advertised in inter-area-
      prefix-LSAs.

  o   If the router's router-LSA R-bit is clear, only IPv6 prefixes
      associated with local interfaces MAY be advertised in
      inter-area-prefix-LSAs. Non-local IPv6 prefixes, e.g., those 
      advertised by other routers and installed during the SPF computation,
      MUST NOT be advertised in inter-area-prefixes-LSAs. 
```

**提交**：Michael Barnes · 2012-09-12

### EID 3352 · Technical · Section 4.4.3.6

[Errata 详情页](https://www.rfc-editor.org/errata/eid3352)

**原文（Original Text）**

```
   o  Link-local addresses can never be advertised in AS-external-LSAs.
```

**更正（Corrected Text）**

```
   o  Link-local addresses can never be advertised in AS-external-LSAs.

   o  If the router's router-LSA R-bit is clear, only IPv6 prefixes
      associated with local interfaces MAY be advertised in AS-external-LSAs.
      Non-local IPv6 prefixes, e.g., those exported from other routing
      protocols, MUST NOT be advertised in AS-external-LSAs. 
```

**提交**：Michael Barnes · 2012-09-12

### EID 3357 · Technical · Section C.7

[Errata 详情页](https://www.rfc-editor.org/errata/eid3357)

**原文（Original Text）**

```
   Host IPv6 prefix
      An IPv6 prefix belonging to the directly connected host.  This
      must not be a valid IPv6 global prefix.
```

**更正（Corrected Text）**

```
   Host IPv6 prefix
      An IPv6 prefix belonging to the directly connected host.  This
      must be a valid IPv6 global prefix.
```

**说明（Notes）**：http://www.ietf.org/mail-archive/web/ospf/current/msg06446.html

**提交**：David Ward · 2012-09-17

---

## RFC 6549 — OSPFv2 Multi-Instance Extensions

共 1 条 Verified errata。

### EID 4041 · Editorial · Section 8

[Errata 详情页](https://www.rfc-editor.org/errata/eid4041)

**原文（Original Text）**

```
8.  IANA Considerations

The size of the AuType field is reduced from 16 octets to 8 octets.
This changes the OSPF Authentication Codes registry in that the
values 256-65535 are no longer defined and are therefore deprecated.
There is no backward compatibility issue since this range of values
was previously defined as "Reserved and should not be assigned".
```

**更正（Corrected Text）**

```
8.  IANA Considerations

The size of the AuType field is reduced from 16 bits to 8 bits.
This changes the OSPF Authentication Codes registry in that the
values 256-65535 are no longer defined and are therefore deprecated.
There is no backward compatibility issue since this range of values
was previously defined as "Reserved and should not be assigned".
```

**说明（Notes）**：Earlier in RFC6549 Section 2. OSPFv2 Instance Packet Encoding, Paragraph 2 states "All fields are as defined in [OSPFV2] except that the Instance ID field is new, and the AuType field is reduced to 8 bits from 16 bits without any change in meaning.  The Instance ID field is defined as follows:".  The proposed corrected text makes section 8 consistent with section 2.

**提交**：Jim Young · 2014-07-05

---

## RFC 6860 — Hiding Transit-Only Networks in OSPF

共 1 条 Verified errata。

### EID 3977 · Technical · Section 3

[Errata 详情页](https://www.rfc-editor.org/errata/eid3977)

**原文（Original Text）**

```
   To hide a transit-only network in [OSPFv3], the IPv6 address prefixes
   are omitted from the router-LSA.  Consequently, when a Designated
   Router builds an intra-area-prefix-LSA referencing a network-LSA,
   these IPv6 address prefixes will be omitted.
```

**更正（Corrected Text）**

```
   To hide a transit-only network in [OSPFv3], the associated IPv6
   address prefixes MUST be omitted from the link-LSA. Consequently,
   when a Designated Router builds an intra-area-prefix-LSA referencing
   a network-LSA, these IPv6 address prefixes will be omitted.
```

**说明（Notes）**：The change essentially reverts the paragraph back to the formulation from http://tools.ietf.org/html/draft-ietf-ospf-prefix-hiding-05#section-3 . Most importantly, the term "router-LSA" is replaced with "link-LSA", as there are already no prefixes carried in OSFPv3 router-LSA whatsoever, and the removal of transit-network prefixes influences link-LSAs and intra-area-prefix-LSAs. Also, the change reintroduces the keyword "MUST" that underlines the behavior that is crucial to the proper implementation of the feature.

**提交**：Peter Paluch · 2014-04-28

---

## 无 Verified errata 的 RFC

RFC 5709、RFC 6845、RFC 7474、RFC 7503、RFC 8042、RFC 8362、RFC 9355、RFC 9454
