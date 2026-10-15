# Human check for G-M1

Mark each variant `yes` if it asks the same question with the same answer as the original, else `no`, with a one-line reason. 10 per family, chosen by hash, not by quality.

## tm2:1c053a12eaaa|rephrase|c3

**Original**

An isosceles trapezoid has an inscribed circle tangent to each of its four sides. The radius of the circle is $3$, and the area of the trapezoid is $72$. Let the parallel sides of the trapezoid have lengths $r$ and $s$, with $r \neq s$. Find $r^2+s^2$

**Variant**

An isosceles trapezoid is circumscribed about a circle that touches all four of its sides. Given that the circle's radius is $3$ and the trapezoid's area is $72$, denote the lengths of the parallel sides as $r$ and $s$, where $r \neq s$. Compute $r^2+s^2$.

Answer-preserving: `yes / no` — reason:

## tm2:b93905359e1a|rephrase|c1

**Original**

Patrick started walking at a constant rate along a straight road from school to the park.
One hour after Patrick left, Tanya started running along the same road from school to the park.
One hour after Tanya left, Jose started bicycling along the same road from school to the park.
Tanya ran at a constant rate of $2$ miles per hour faster than Patrick walked,
Jose bicycled at a constant rate of $7$ miles per hour faster than Tanya ran,
and all three arrived at the park at the same time.
The distance from the school to the park is $\frac{m}{n}$ miles,
where $m$ and $n$ are relatively prime positive integers. Find $m + n$.

**Variant**

Patrick set out at a steady pace along a straight path from the school to the park.
Exactly one hour after Patrick’s departure, Tanya began running along the same path from the school to the park.
Exactly one hour after Tanya’s departure, Jose started riding a bicycle along the same path from the school to the park.
Tanya’s constant running speed exceeded Patrick’s walking speed by 2 miles per hour,
Jose’s constant cycling speed exceeded Tanya’s running speed by 7 miles per hour,
and all three reached the park simultaneously.
The school-to-park distance is $\frac{m}{n}$ miles,
with $m$ and $n$ relatively prime positive integers. Compute $m + n$.

Answer-preserving: `yes / no` — reason:

## tm2:de9f9b5f7e8e|rephrase|c1

**Original**

Find the sum of all real numbers $r$ such that there is at least one point where the circle with radius $r$ centered at $(1, 79)$ is tangent to the parabola with equation $y = \frac{1}{2}(x-1)^2 - 6.$

**Variant**

Determine the total of all real numbers \( r \) for which the circle of radius \( r \) centered at \( (1, 79) \) touches the parabola given by \( y = \frac{1}{2}(x-1)^2 - 6 \) at one or more points.

Answer-preserving: `yes / no` — reason:

## tm2:66ce9de758ec|rephrase|c1

**Original**

Find the three-digit number $n$ such that writing any other three-digit number $10^{2024}$ times in a row 
and $10^{2024}+2$ times in a row results in two numbers divisible by $n$.

**Variant**

Determine the three-digit number \( n \) for which appending any other three-digit number \( 10^{2024} \) times consecutively and \( 10^{2024}+2 \) times consecutively yields two numbers that are both divisible by \( n \).

Answer-preserving: `yes / no` — reason:

## tm2:a2c3d45c9820|rephrase|c1

**Original**

On a blackboard, Ken starts off by writing a positive integer $n$ and then applies the following move until he first reaches $1$. Given that the number on the board is $m$, he chooses a base $b$, where $2 \leq b \leq m$, and considers the unique base-$b$ representation of $m$,
\begin{equation*}
    m = \sum_{k = 0}^\infty a_k \cdot b^k
\end{equation*}
where $a_k$ are non-negative integers and $0 \leq a_k < b$ for each $k$. Ken then erases $m$ on the blackboard and replaces it with $\sum\limits_{k = 0}^\infty a_k$.

Across all choices of $1 \leq n \leq 10^{10^5}$, the largest possible number of moves Ken could make is $M$. What is the remainder when $M$ is divided by $10^{5}$?

**Variant**

Ken begins by writing a positive integer \(n\) on a blackboard and repeatedly performs the following operation until the number becomes \(1\). When the current number is \(m\), he selects a base \(b\) with \(2 \leq b \leq m\), and writes \(m\) in its unique base-\(b\) expansion
\begin{equation*}
    m = \sum_{k = 0}^\infty a_k \cdot b^k
\end{equation*}
where each \(a_k\) is a non-negative integer satisfying \(0 \leq a_k < b\). He then erases \(m\) and writes \(\sum\limits_{k = 0}^\infty a_k\) in its place.

Let \(M\) be the maximum number of moves Ken can take over all initial values \(1 \leq n \leq 10^{10^5}\). Find the remainder when \(M\) is divided by \(10^{5}\).

Answer-preserving: `yes / no` — reason:

## tm2:de9f9b5f7e8e|rephrase|c3

**Original**

Find the sum of all real numbers $r$ such that there is at least one point where the circle with radius $r$ centered at $(1, 79)$ is tangent to the parabola with equation $y = \frac{1}{2}(x-1)^2 - 6.$

**Variant**

Determine the sum of all real numbers \( r \) for which there exists at least one point at which the circle centered at \( (1, 79) \) with radius \( r \) is tangent to the parabola given by \( y = \frac{1}{2}(x-1)^2 - 6 \).

Answer-preserving: `yes / no` — reason:

## tm2:e0b8b1fb3c23|rephrase|c2

**Original**

The $27$ cells of a $3 \times 9$ grid are filled in using the numbers $1$ through $9$ so that each row contains $9$ different numbers, and each of the three $3 \times 3$ blocks heavily outlined in the example below contains $9$ different numbers, as in the first three rows of a Sudoku puzzle.

\[
\begin{array}{|c|c|c||c|c|c||c|c|c|}
\hline
4 & 2 & 8 & 9 & 6 & 3 & 1 & 7 & 5 \\
\hline
3 & 7 & 9 & 5 & 2 & 1 & 6 & 8 & 4 \\
\hline
5 & 6 & 1 & 8 & 4 & 7 & 9 & 2 & 3 \\
\hline
\end{array}
\]
The number of different ways to fill such a grid can be written as $p^a \cdot q^b \cdot r^c \cdot s^d$ where $p$, $q$, $r$, and $s$ are distinct prime numbers and $a$, $b$, $c$, $d$ are positive integers. Find $p \cdot a + q \cdot b + r \cdot c + s \cdot d$.

**Variant**

A $3 \times 9$ grid is filled with the digits $1$ through $9$ in each of its $27$ cells so that every row contains all $9$ distinct digits and each of the three heavily outlined $3 \times 3$ blocks (as shown in the example) contains all $9$ distinct digits, matching the first three rows of a Sudoku puzzle.

\[
\begin{array}{|c|c|c||c|c|c||c|c|c|}
\hline
4 & 2 & 8 & 9 & 6 & 3 & 1 & 7 & 5 \\
\hline
3 & 7 & 9 & 5 & 2 & 1 & 6 & 8 & 4 \\
\hline
5 & 6 & 1 & 8 & 4 & 7 & 9 & 2 & 3 \\
\hline
\end{array}
\]
The total number of such fillings can be expressed as $p^a \cdot q^b \cdot r^c \cdot s^d$ with distinct primes $p$, $q$, $r$, $s$ and positive integers $a$, $b$, $c$, $d$. Compute $p \cdot a + q \cdot b + r \cdot c + s \cdot d$.

Answer-preserving: `yes / no` — reason:

## tm2:b93905359e1a|rephrase|c2

**Original**

Patrick started walking at a constant rate along a straight road from school to the park.
One hour after Patrick left, Tanya started running along the same road from school to the park.
One hour after Tanya left, Jose started bicycling along the same road from school to the park.
Tanya ran at a constant rate of $2$ miles per hour faster than Patrick walked,
Jose bicycled at a constant rate of $7$ miles per hour faster than Tanya ran,
and all three arrived at the park at the same time.
The distance from the school to the park is $\frac{m}{n}$ miles,
where $m$ and $n$ are relatively prime positive integers. Find $m + n$.

**Variant**

Patrick began walking at a steady pace along a straight road from the school to the park.
Tanya set off running along the same road from school to park one hour after Patrick's departure.
Jose started riding his bicycle along the same road from school to park one hour after Tanya left.
Tanya's constant running speed exceeded Patrick's walking speed by 2 miles per hour,
Jose's constant cycling speed exceeded Tanya's running speed by 7 miles per hour,
and all three reached the park simultaneously.
The school-to-park distance equals $\frac{m}{n}$ miles,
with $m$ and $n$ being relatively prime positive integers. Compute $m + n$.

Answer-preserving: `yes / no` — reason:

## tm2:4b85dfb90ce0|rephrase|c1

**Original**

On $\triangle ABC$ points $A, D, E$, and $B$ lie in that order on side $\overline{AB}$ with $AD = 14$, $DE = 44$, $EB = 30$. Points $A, F, G$ and $C$ lie in that order on side $\overline{AC}$ with $AF = 9$, $FG = 144$, and $GC = 255$. Let $M$ be the reflection of $D$ through $F$, and let $N$ be the reflection of $G$ through $E$. Quadrilateral $DEGF$ has area $243$. Find the area of heptagon $AFNBCEM$.

\begin{tikzpicture}[scale=0.07, line join=round, line cap=round, >=stealth]

    \coordinate (A) at (100,100);

    \coordinate (D) at (95,80);
    \coordinate (F) at (130,80);
    \coordinate (M) at (165,80);

    \coordinate (N) at (0,50);
    \coordinate (E) at (87.5,50);
    \coordinate (G) at (175,50);

    \coordinate (B) at ($(D)!2!(E)$);
    \coordinate (C) at ($(F)!2!(G)$);
    
    \fill[draw=black, fill=gray!20] (N) -- (E) -- (M) -- (F) -- cycle;
    \fill[draw=black, fill=gray!20] (N) -- (E) -- (C) -- (B) -- cycle;
    \fill[draw=black, fill=gray!20] (A) -- (F) -- (M) --  cycle;
    
    \draw[line width=0.5mm] (A) -- (B) -- (C) -- cycle;

    \draw (D) -- (M);
    \draw (G) -- (N);
    
    \foreach \point in {A,B,C,D,E,F,G,M,N}
    \filldraw [black] (\point) circle (20pt);
    
    \node[above]  at (A) {$A$};
    \node[below]       at (B) {$B$};
    \node[below]  at (C) {$C$};
    \node[left]       at (D) {$D$};
    \node[above left]       at (E) {$E$};
    \node[below]        at (F) {$F$};
    \node[below left]        at (G) {$G$};
    \node[right]        at (M) {$M$};
    \node[left]       at (N) {$N$};
    
\end{tikzpicture}


**Variant**

On $\triangle ABC$, the points $A, D, E, B$ appear consecutively on side $\overline{AB}$ with $AD = 14$, $DE = 44$, $EB = 30$. The points $A, F, G, C$ appear consecutively on side $\overline{AC}$ with $AF = 9$, $FG = 144$, $GC = 255$. Let $M$ be the reflection of $D$ across $F$, and let $N$ be the reflection of $G$ across $E$. The quadrilateral $DEGF$ has area $243$. Compute the area of heptagon $AFNBCEM$.

\begin{tikzpicture}[scale=0.07, line join=round, line cap=round, >=stealth]

    \coordinate (A) at (100,100);

    \coordinate (D) at (95,80);
    \coordinate (F) at (130,80);
    \coordinate (M) at (165,80);

    \coordinate (N) at (0,50);
    \coordinate (E) at (87.5,50);
    \coordinate (G) at (175,50);

    \coordinate (B) at ($(D)!2!(E)$);
    \coordinate (C) at ($(F)!2!(G)$);
    
    \fill[draw=black, fill=gray!20] (N) -- (E) -- (M) -- (F) -- cycle;
    \fill[draw=black, fill=gray!20] (N) -- (E) -- (C) -- (B) -- cycle;
    \fill[draw=black, fill=gray!20] (A) -- (F) -- (M) --  cycle;
    
    \draw[line width=0.5mm] (A) -- (B) -- (C) -- cycle;

    \draw (D) -- (M);
    \draw (G) -- (N);
    
    \foreach \point in {A,B,C,D,E,F,G,M,N}
    \filldraw [black] (\point) circle (20pt);
    
    \node[above]  at (A) {$A$};
    \node[below]       at (B) {$B$};
    \node[below]  at (C) {$C$};
    \node[left]       at (D) {$D$};
    \node[above left]       at (E) {$E$};
    \node[below]        at (F) {$F$};
    \node[below left]        at (G) {$G$};
    \node[right]        at (M) {$M$};
    \node[left]       at (N) {$N$};
    
\end{tikzpicture}

Answer-preserving: `yes / no` — reason:

## tm2:d746bbceaacc|rephrase|c1

**Original**

Alice writes all positive integers from $1$ to $n$ on the board for some positive integer $n \geq 11$. 
Bob then erases ten of them. The mean of the remaining numbers is $3000/37$. 
The sum of the numbers Bob erased is $S$. 
What is the remainder when $n \times S$ is divided by $997$?

**Variant**

Alice lists every positive integer from 1 up to some integer \(n \geq 11\) on the board.  
Bob deletes ten of these integers.  
After the deletion, the average of the remaining integers equals \(3000/37\).  
Let \(S\) denote the total of the integers Bob deleted.  
Compute the remainder when \(n \times S\) is divided by 997.

Answer-preserving: `yes / no` — reason:

## tm2:3f23a5b7d61a|rename|c1

**Original**

Find the number of integers less than or equal to 100 that are equal to $a+b+ab$ for some choice of distinct positive integers a and b.

**Variant**

Find the number of integers less than or equal to 100 that are equal to \(x+y+xy\) for some choice of distinct positive integers x and y.

Answer-preserving: `yes / no` — reason:

## tm2:79f835e18839|rename|c1

**Original**

Let $\triangle ABC$ be a triangle with $D$ on $\overline{BC}$ such that $\overline{AD}$ bisects $\angle BAC.$ Let $\omega$ be the circle that passes through $A$ and is tangent to segment $\overline{BC}$ at $D.$ Let $E \neq A$ and $F \neq A$ be the intersections of $\omega$ with segments $\overline{AB}$ and $\overline{AC},$ respectively. Suppose that $AB = 1628, AC = 932,$ and all of $AE, AF, BD,$ and $CD$ are positive integers. Find the sum of all possible values of $BC.$

**Variant**

Let \(\triangle PQR\) be a triangle with \(S\) on \(\overline{QR}\) such that \(\overline{PS}\) bisects \(\angle QPR.\) Let \(\gamma\) be the circle that passes through \(P\) and is tangent to segment \(\overline{QR}\) at \(S.\) Let \(T \neq P\) and \(U \neq P\) be the intersections of \(\gamma\) with segments \(\overline{PQ}\) and \(\overline{PR},\) respectively. Suppose that \(PQ = 1628, PR = 932,\) and all of \(PT, PU, QS,\) and \(RS\) are positive integers. Find the sum of all possible values of \(QR.\)

Answer-preserving: `yes / no` — reason:

## tm2:4640f89c3952|rename|c2

**Original**

A real number $x$ satisfies $\sqrt[20]{x^{\log_{2026}x}}=26x$.
What is the number of positive divisors of the product of all possible positive values of $x$?

**Variant**

A real number $y$ satisfies \(\sqrt[20]{y^{\log_{2026}y}}=26y\).
What is the number of positive divisors of the product of all possible positive values of $y$?

Answer-preserving: `yes / no` — reason:

## tm2:37fec9bd6af3|rename|c0

**Original**

For integers $a$ and $b,$ let $a \circ b = a - b$ if $a$ is odd and $b$ is even, and $a+b$ otherwise. Find the number of sequences $a_1, a_2, a_3, \ldots, a_n$ of positive integers such that
\[
a_1 + a_2 + a_3 + \cdots + a_n = 12 \quad \text{and} \quad a_1 \circ a_2 \circ a_3 \circ \cdots \circ a_n = -8
\]
where the operations are performed from left to right; that is, $a_1 \circ a_2 \circ a_3$ means $(a_1 \circ a_2) \circ a_3.$

**Variant**

For integers \(x\) and \(y,\) let \(x \star y = x - y\) if \(x\) is odd and \(y\) is even, and \(x+y\) otherwise. Find the number of sequences \(b_1, b_2, b_3, \ldots, b_m\) of positive integers such that

\[
b_1 + b_2 + b_3 + \cdots + b_m = 12 \quad \text{and} \quad b_1 \star b_2 \star b_3 \star \cdots \star b_m = -8
\]

where the operations are performed from left to right; that is, \(b_1 \star b_2 \star b_3\) means \((b_1 \star b_2) \star b_3.\)

Answer-preserving: `yes / no` — reason:

## tm2:66ce9de758ec|rename|c1

**Original**

Find the three-digit number $n$ such that writing any other three-digit number $10^{2024}$ times in a row 
and $10^{2024}+2$ times in a row results in two numbers divisible by $n$.

**Variant**

Find the three-digit number \(m\) such that writing any other three-digit number \(10^{2024}\) times in a row and \(10^{2024}+2\) times in a row results in two numbers divisible by \(m\).

Answer-preserving: `yes / no` — reason:

## tm2:173dbff58807|rename|c0

**Original**

Let $f \colon \mathbb{Z}_{\geq 1} \to \mathbb{Z}_{\geq 1}$ be a function such that for all positive integers $m$ and $n$, 
\begin{equation*}
    f(m) + f(n) = f(m + n + mn).
\end{equation*}
Across all functions $f$ such that $f(n) \leq 1000$ for all $n \leq 1000$, how many different values can $f(2024)$ take?

**Variant**

Let \(g \colon \mathbb{Z}_{\geq 1} \to \mathbb{Z}_{\geq 1}\) be a function such that for all positive integers \(k\) and \(l\), 
\begin{equation*}
    g(k) + g(l) = g(k + l + kl).
\end{equation*}
Across all functions \(g\) such that \(g(n) \leq 1000\) for all \(n \leq 1000\), how many different values can \(g(2024)\) take?

Answer-preserving: `yes / no` — reason:

## tm2:1c053a12eaaa|rename|c2

**Original**

An isosceles trapezoid has an inscribed circle tangent to each of its four sides. The radius of the circle is $3$, and the area of the trapezoid is $72$. Let the parallel sides of the trapezoid have lengths $r$ and $s$, with $r \neq s$. Find $r^2+s^2$

**Variant**

An isosceles trapezoid has an inscribed circle tangent to each of its four sides. The radius of the circle is \(3\), and the area of the trapezoid is \(72\). Let the parallel sides of the trapezoid have lengths \(u\) and \(v\), with \(u \neq v\). Find \(u^2+v^2\)

Answer-preserving: `yes / no` — reason:

## tm2:66ce9de758ec|rename|c3

**Original**

Find the three-digit number $n$ such that writing any other three-digit number $10^{2024}$ times in a row 
and $10^{2024}+2$ times in a row results in two numbers divisible by $n$.

**Variant**

Find the three-digit number \( k \) such that writing any other three-digit number \( 10^{2024} \) times in a row 
and \( 10^{2024}+2 \) times in a row results in two numbers divisible by \( k \).

Answer-preserving: `yes / no` — reason:

## tm2:e0b8b1fb3c23|rename|c1

**Original**

The $27$ cells of a $3 \times 9$ grid are filled in using the numbers $1$ through $9$ so that each row contains $9$ different numbers, and each of the three $3 \times 3$ blocks heavily outlined in the example below contains $9$ different numbers, as in the first three rows of a Sudoku puzzle.

\[
\begin{array}{|c|c|c||c|c|c||c|c|c|}
\hline
4 & 2 & 8 & 9 & 6 & 3 & 1 & 7 & 5 \\
\hline
3 & 7 & 9 & 5 & 2 & 1 & 6 & 8 & 4 \\
\hline
5 & 6 & 1 & 8 & 4 & 7 & 9 & 2 & 3 \\
\hline
\end{array}
\]
The number of different ways to fill such a grid can be written as $p^a \cdot q^b \cdot r^c \cdot s^d$ where $p$, $q$, $r$, and $s$ are distinct prime numbers and $a$, $b$, $c$, $d$ are positive integers. Find $p \cdot a + q \cdot b + r \cdot c + s \cdot d$.

**Variant**

The $27$ cells of a $3 \times 9$ grid are filled in using the numbers $1$ through $9$ so that each row contains $9$ different numbers, and each of the three $3 \times 3$ blocks heavily outlined in the example below contains $9$ different numbers, as in the first three rows of a Sudoku puzzle.

\[
\begin{array}{|c|c|c||c|c|c||c|c|c|}
\hline
4 & 2 & 8 & 9 & 6 & 3 & 1 & 7 & 5 \\
\hline
3 & 7 & 9 & 5 & 2 & 1 & 6 & 8 & 4 \\
\hline
5 & 6 & 1 & 8 & 4 & 7 & 9 & 2 & 3 \\
\hline
\end{array}
\]
The number of different ways to fill such a grid can be written as $m^e \cdot n^f \cdot u^g \cdot v^h$ where $m$, $n$, $u$, and $v$ are distinct prime numbers and $e$, $f$, $g$, $h$ are positive integers. Find $m \cdot e + n \cdot f + u \cdot g + v \cdot h$.

Answer-preserving: `yes / no` — reason:

## tm2:f952eeb78b2a|rename|c4

**Original**

Let $ABC$ be a triangle with $BC=108$, $CA=126$, and $AB=39$. Point $X$ lies on segment $AC$ such that $BX$ 
bisects $\angle CBA$. Let $\omega$ be the circumcircle of triangle $ABX$. Let $Y$ be a point on $\omega$ different 
from $X$ such that $CX=CY$. Line $XY$ meets $BC$ at $E$. The length of the segment $BE$ can be written 
as $\frac{m}{n}$, where $m$ and $n$ are coprime positive integers. Find $m+n$.

**Variant**

Let \(PQR\) be a triangle with \(QR=108\), \(RP=126\), and \(PQ=39\). Point \(Z\) lies on segment \(PR\) such that \(QZ\) 
bisects \(\angle RQP\). Let \(\Omega\) be the circumcircle of triangle \(PQZ\). Let \(W\) be a point on \(\Omega\) different 
from \(Z\) such that \(RZ=RW\). Line \(ZW\) meets \(QR\) at \(F\). The length of the segment \(QF\) can be written 
as \(\frac{a}{b}\), where \(a\) and \(b\) are coprime positive integers. Find \(a+b\).

Answer-preserving: `yes / no` — reason:

## tm2:ca873e52fbda|domain|c3

**Original**

Let $N$ be the number of positive integer divisors of $17017^{17}$ that leave a remainder of $5$ when divided by $12$. Find $N$.

**Variant**

A factory labels every item it produces with a serial number that is a positive integer divisor of \(17017^{17}\). Each item is then packed into a crate whose number is the remainder when the serial number is divided by 12. Find the number \(N\) of items packed into crates numbered 5.

Answer-preserving: `yes / no` — reason:

## tm2:49981d06f65d|domain|c1

**Original**

Triangle $ABC$ has side length $AB = 20$ and circumradius $R = 26$. Let $D$ be the foot of the perpendicular from $C$ to the line $AB$. What is the greatest possible length of segment $CD$?

**Variant**

A triangular plot of land $ABC$ has fence side $AB = 20$ meters and is inscribed in a circular park of radius $R = 26$ meters. Let $D$ be the point where a straight irrigation channel from corner $C$ meets the fence $AB$ at a right angle. What is the greatest possible length of the irrigation channel $CD$?

Answer-preserving: `yes / no` — reason:

## tm2:cd15d0c0441c|domain|c3

**Original**

The Fibonacci numbers are defined as follows: $F_0 = 0$, $F_1 = 1$, and $F_{n+1} = F_n + F_{n-1}$ for $n \geq 1$.
There are $N$ positive integers $n$ strictly less than $10^{101}$ such that $n^2 + (n+1)^2$ is a multiple of 5
but $F_{n-1}^2 + F_n^2$ is not. How many prime factors does $N$ have, counted with multiplicity?

**Variant**

A colony of space algae reproduces daily. Let \(F_0 = 0\), \(F_1 = 1\), and \(F_{n+1} = F_n + F_{n-1}\) for \(n \geq 1\) represent the number of algae cells on day \(n\). There are \(N\) positive integers \(n\) strictly less than \(10^{101}\) such that the combined mass of algae on days \(n\) and \(n+1\) (measured in special units where mass equals \(n^2 + (n+1)^2\)) is a multiple of 5, but the sum of the squares of the algae counts on days \(n-1\) and \(n\) is not a multiple of 5. How many prime factors does \(N\) have, counted with multiplicity?

Answer-preserving: `yes / no` — reason:

## tm2:a2c3d45c9820|domain|c3

**Original**

On a blackboard, Ken starts off by writing a positive integer $n$ and then applies the following move until he first reaches $1$. Given that the number on the board is $m$, he chooses a base $b$, where $2 \leq b \leq m$, and considers the unique base-$b$ representation of $m$,
\begin{equation*}
    m = \sum_{k = 0}^\infty a_k \cdot b^k
\end{equation*}
where $a_k$ are non-negative integers and $0 \leq a_k < b$ for each $k$. Ken then erases $m$ on the blackboard and replaces it with $\sum\limits_{k = 0}^\infty a_k$.

Across all choices of $1 \leq n \leq 10^{10^5}$, the largest possible number of moves Ken could make is $M$. What is the remainder when $M$ is divided by $10^{5}$?

**Variant**

A factory starts with a stockpile of \(n\) identical widgets and runs the following process until only one widget remains.  
When the current stock is \(m\) widgets, the foreman picks a crate size \(b\) with \(2 \le b \le m\), packs the widgets into as many full crates as possible (each crate holds \(b\) widgets), and records the exact packing by the infinite sum

\[
m = \sum_{k=0}^\infty a_k \cdot b^k
\]

where every \(a_k\) is the number of leftover widgets after filling all crates of size \(b^{k+1}\), so \(0 \le a_k < b\).  
He then discards all crates and sets the new stock to the total number of loose widgets left over:

\[
\sum_{k=0}^\infty a_k.
\]

Across all initial stockpiles \(1 \le n \le 10^{10^5}\), the largest possible number of packing steps the factory can perform is \(M\).  
What is the remainder when \(M\) is divided by \(10^5\)?

Answer-preserving: `yes / no` — reason:

## tm2:1c053a12eaaa|domain|c4

**Original**

An isosceles trapezoid has an inscribed circle tangent to each of its four sides. The radius of the circle is $3$, and the area of the trapezoid is $72$. Let the parallel sides of the trapezoid have lengths $r$ and $s$, with $r \neq s$. Find $r^2+s^2$

**Variant**

A factory produces two special metal plates, one of length \(r\) and one of length \(s\), with \(r \neq s\). These plates are placed horizontally on a conveyor belt, and between them runs a cylindrical roller of radius \(3\) that touches both plates and the two slanted guide rails that connect their ends. The total area enclosed between the two plates, the guide rails, and the roller is \(72\). Find \(r^2 + s^2\).

Answer-preserving: `yes / no` — reason:

## tm2:4fb5cc7c784b|domain|c4

**Original**

Alice and Bob are each holding some integer number of sweets. Alice says to Bob: ``If we each added the number of sweets we're holding to our (positive integer) age, my answer would be double yours. If we took the product, then my answer would be four times yours.'' Bob replies: ``Why don't you give me five of your sweets because then both our sum and product would be equal.'' What is the product of Alice and Bob's ages?

**Variant**

Two rival bakeries, Artisan A and Boutique B, each have a certain positive integer number of cupcakes on display. The manager of Artisan A emails the manager of Boutique B: “If each of us added our cupcake count to our (positive integer) years in business, my total would be double yours. If we multiplied our cupcake counts instead, my result would be four times yours.” The manager of Boutique B replies: “Why don’t you send me five of your cupcakes? Then both our sum and our product would be the same.” What is the product of the two bakeries’ years in business?

Answer-preserving: `yes / no` — reason:

## tm2:37fec9bd6af3|domain|c4

**Original**

For integers $a$ and $b,$ let $a \circ b = a - b$ if $a$ is odd and $b$ is even, and $a+b$ otherwise. Find the number of sequences $a_1, a_2, a_3, \ldots, a_n$ of positive integers such that
\[
a_1 + a_2 + a_3 + \cdots + a_n = 12 \quad \text{and} \quad a_1 \circ a_2 \circ a_3 \circ \cdots \circ a_n = -8
\]
where the operations are performed from left to right; that is, $a_1 \circ a_2 \circ a_3$ means $(a_1 \circ a_2) \circ a_3.$

**Variant**

At a robotics camp, each team designs a sequence of modules labeled \(a_1, a_2, \ldots, a_n\) with positive integer power levels.  The camp defines a special “merge” operation \(\circ\): if the left module’s level is odd and the right one’s is even, the merged level is their difference; otherwise it is their sum.  Sequences are tested by merging from left to right: first \(a_1\circ a_2\), then that result \(\circ\, a_3\), and so on.  How many sequences of positive integer power levels satisfy

\[
a_1 + a_2 + a_3 + \cdots + a_n = 12 \quad \text{and} \quad a_1 \circ a_2 \circ a_3 \circ \cdots \circ a_n = -8
\]

with the operations performed left-to-right?

Answer-preserving: `yes / no` — reason:

## tm2:37fec9bd6af3|domain|c1

**Original**

For integers $a$ and $b,$ let $a \circ b = a - b$ if $a$ is odd and $b$ is even, and $a+b$ otherwise. Find the number of sequences $a_1, a_2, a_3, \ldots, a_n$ of positive integers such that
\[
a_1 + a_2 + a_3 + \cdots + a_n = 12 \quad \text{and} \quad a_1 \circ a_2 \circ a_3 \circ \cdots \circ a_n = -8
\]
where the operations are performed from left to right; that is, $a_1 \circ a_2 \circ a_3$ means $(a_1 \circ a_2) \circ a_3.$

**Variant**

In a card game, for integers $a$ and $b,$ let $a \circ b = a - b$ if $a$ is odd and $b$ is even, and $a+b$ otherwise. Find the number of sequences $a_1, a_2, a_3, \ldots, a_n$ of positive integers such that

\[
a_1 + a_2 + a_3 + \cdots + a_n = 12 \quad \text{and} \quad a_1 \circ a_2 \circ a_3 \circ \cdots \circ a_n = -8
\]

where the operations are performed from left to right; that is, $a_1 \circ a_2 \circ a_3$ means $(a_1 \circ a_2) \circ a_3.$

Answer-preserving: `yes / no` — reason:

## tm2:66ce9de758ec|domain|c3

**Original**

Find the three-digit number $n$ such that writing any other three-digit number $10^{2024}$ times in a row 
and $10^{2024}+2$ times in a row results in two numbers divisible by $n$.

**Variant**

A factory labels its products with three-digit serial codes.  Find the three-digit number \(n\) such that if any other three-digit code is printed \(10^{2024}\) times in a row on a label, and then printed \(10^{2024}+2\) times in a row on a second label, both long labels are divisible by \(n\).

Answer-preserving: `yes / no` — reason:

## tm2:49981d06f65d|domain|c3

**Original**

Triangle $ABC$ has side length $AB = 20$ and circumradius $R = 26$. Let $D$ be the foot of the perpendicular from $C$ to the line $AB$. What is the greatest possible length of segment $CD$?

**Variant**

A triangular billboard \(ABC\) is mounted on a pole.  The edge \(AB\) measures 20 ft, and the billboard fits exactly inside a circle of radius 26 ft.  Let \(D\) be the point on the ground directly below \(C\) when the billboard is held vertically so that the line \(AB\) lies flat on the ground.  What is the greatest possible height of \(C\) above the ground?

Answer-preserving: `yes / no` — reason:

## tm2:f952eeb78b2a|distract|c2

**Original**

Let $ABC$ be a triangle with $BC=108$, $CA=126$, and $AB=39$. Point $X$ lies on segment $AC$ such that $BX$ 
bisects $\angle CBA$. Let $\omega$ be the circumcircle of triangle $ABX$. Let $Y$ be a point on $\omega$ different 
from $X$ such that $CX=CY$. Line $XY$ meets $BC$ at $E$. The length of the segment $BE$ can be written 
as $\frac{m}{n}$, where $m$ and $n$ are coprime positive integers. Find $m+n$.

**Variant**

Let \(ABC\) be a triangle with \(BC=108\), \(CA=126\), and \(AB=39\). Point \(X\) lies on segment \(AC\) such that \(BX\) 
bisects \(\angle CBA\). Let \(\omega\) be the circumcircle of triangle \(ABX\). Let \(Y\) be a point on \(\omega\) different 
from \(X\) such that \(CX=CY\). Line \(XY\) meets \(BC\) at \(E\). The length of the segment \(BE\) can be written 
as \(\frac{m}{n}\), where \(m\) and \(n\) are coprime positive integers. Find \(m+n\).

Answer-preserving: `yes / no` — reason:

## tm2:f952eeb78b2a|distract|c3

**Original**

Let $ABC$ be a triangle with $BC=108$, $CA=126$, and $AB=39$. Point $X$ lies on segment $AC$ such that $BX$ 
bisects $\angle CBA$. Let $\omega$ be the circumcircle of triangle $ABX$. Let $Y$ be a point on $\omega$ different 
from $X$ such that $CX=CY$. Line $XY$ meets $BC$ at $E$. The length of the segment $BE$ can be written 
as $\frac{m}{n}$, where $m$ and $n$ are coprime positive integers. Find $m+n$.

**Variant**

Let \(ABC\) be a triangle with \(BC=108\), \(CA=126\), and \(AB=39\). The area of triangle \(ABC\) is 2106. Point \(X\) lies on segment \(AC\) such that \(BX\) 
bisects \(\angle CBA\). Let \(\omega\) be the circumcircle of triangle \(ABX\). Let \(Y\) be a point on \(\omega\) different 
from \(X\) such that \(CX=CY\). Line \(XY\) meets \(BC\) at \(E\). The length of the segment \(BE\) can be written 
as \(\frac{m}{n}\), where \(m\) and \(n\) are coprime positive integers. Find \(m+n\).

Answer-preserving: `yes / no` — reason:

## tm2:f952eeb78b2a|distract|c0

**Original**

Let $ABC$ be a triangle with $BC=108$, $CA=126$, and $AB=39$. Point $X$ lies on segment $AC$ such that $BX$ 
bisects $\angle CBA$. Let $\omega$ be the circumcircle of triangle $ABX$. Let $Y$ be a point on $\omega$ different 
from $X$ such that $CX=CY$. Line $XY$ meets $BC$ at $E$. The length of the segment $BE$ can be written 
as $\frac{m}{n}$, where $m$ and $n$ are coprime positive integers. Find $m+n$.

**Variant**

Let $ABC$ be a triangle with $BC=108$, $CA=126$, and $AB=39$. Point $X$ lies on segment $AC$ such that $BX$ 
bisects $\angle CBA$. Let $\omega$ be the circumcircle of triangle $ABX$. Let $Y$ be a point on $\omega$ different 
from $X$ such that $CX=CY$. Line $XY$ meets $BC$ at $E$. The length of the segment $BE$ can be written 
as $\frac{m}{n}$, where $m$ and $n$ are coprime positive integers. Find $m+n$. (The inradius of triangle $ABC$ is $\frac{45\sqrt{231}}{22}$.)

Answer-preserving: `yes / no` — reason:

## tm2:2a6c7e39d21b|distract|c1

**Original**

Find the sum of the terms at position $10$ of all arithmetic sequences of integers that have first term equal to $4$ and include both $24$ and $34$ as terms.

**Variant**

Find the sum of the terms at position $10$ of all arithmetic sequences of integers that have first term equal to $4$ and include both $24$ and $34$ as terms. (Note that the number $24$ is also the smallest integer with exactly eight positive divisors.)

Answer-preserving: `yes / no` — reason:

## tm2:2a6c7e39d21b|distract|c2

**Original**

Find the sum of the terms at position $10$ of all arithmetic sequences of integers that have first term equal to $4$ and include both $24$ and $34$ as terms.

**Variant**

Find the sum of the terms at position $10$ of all arithmetic sequences of integers that have first term equal to $4$ and include both $24$ and $34$ as terms. (A curious student once noticed that the number 4 is the smallest composite number that is not a perfect square.)

Answer-preserving: `yes / no` — reason:

## tm2:8dee9d730b71|distract|c0

**Original**

An urn contains $n$ marbles. Each marble is either red or blue, and there are at least $7$ marbles of each color. When $7$ marbles are drawn randomly from the urn without replacement, the probability that exactly $4$ of them are red equals the probability that exactly $5$ of them are red. Find the sum of the $5$ least values of $n$ for which this is possible.

**Variant**

An urn contains $n$ marbles. Each marble is either red or blue, and there are at least $7$ marbles of each color. When $7$ marbles are drawn randomly from the urn without replacement, the probability that exactly $4$ of them are red equals the probability that exactly $5$ of them are red. The urn was purchased from a store that stocks $12$ different colors of marbles, though only red and blue are used here. Find the sum of the $5$ least values of $n$ for which this is possible.

Answer-preserving: `yes / no` — reason:

## tm2:1c053a12eaaa|distract|c3

**Original**

An isosceles trapezoid has an inscribed circle tangent to each of its four sides. The radius of the circle is $3$, and the area of the trapezoid is $72$. Let the parallel sides of the trapezoid have lengths $r$ and $s$, with $r \neq s$. Find $r^2+s^2$

**Variant**

An isosceles trapezoid has an inscribed circle tangent to each of its four sides. The radius of the circle is $3$, and the area of the trapezoid is $72$. The trapezoid's height is equal to the diameter of the circle, which is $6$. Let the parallel sides of the trapezoid have lengths $r$ and $s$, with $r \neq s$. Find $r^2+s^2$

Answer-preserving: `yes / no` — reason:

## tm2:36a9ed0447eb|distract|c2

**Original**

Let $k$ be a real number such that the system
\begin{align*} |25+20i-z|&=5\\ |z-4-k|&=|z-3i-k| \\ \end{align*}
has exactly one complex solution $z$. The sum of all possible values of $k$ can be written as $\frac{m}{n},$ where $m$ and $n$ are relatively prime positive integers. Find $m+n.$ Here $i=\sqrt{-1}.$

**Variant**

Let \(k\) be a real number such that the system
\begin{align*} |25+20i-z|&=5\\ |z-4-k|&=|z-3i-k| \\ \end{align*}
has exactly one complex solution \(z\). The sum of all possible values of \(k\) can be written as \(\frac{m}{n},\) where \(m\) and \(n\) are relatively prime positive integers. Find \(m+n.\) Here \(i=\sqrt{-1}.\) (Note: The point \(25+20i\) lies on a circle centered at the origin with radius \(\sqrt{1025}\).)

Answer-preserving: `yes / no` — reason:

## tm2:cd15d0c0441c|distract|c2

**Original**

The Fibonacci numbers are defined as follows: $F_0 = 0$, $F_1 = 1$, and $F_{n+1} = F_n + F_{n-1}$ for $n \geq 1$.
There are $N$ positive integers $n$ strictly less than $10^{101}$ such that $n^2 + (n+1)^2$ is a multiple of 5
but $F_{n-1}^2 + F_n^2$ is not. How many prime factors does $N$ have, counted with multiplicity?

**Variant**

The Fibonacci numbers are defined as follows: $F_0 = 0$, $F_1 = 1$, and $F_{n+1} = F_n + F_{n-1}$ for $n \geq 1$.
There are $N$ positive integers $n$ strictly less than $10^{101}$ such that $n^2 + (n+1)^2$ is a multiple of 5
but $F_{n-1}^2 + F_n^2$ is not. The number $10^{101}$ itself has 102 digits. How many prime factors does $N$ have, counted with multiplicity?

Answer-preserving: `yes / no` — reason:

## tm2:cd15d0c0441c|distract|c1

**Original**

The Fibonacci numbers are defined as follows: $F_0 = 0$, $F_1 = 1$, and $F_{n+1} = F_n + F_{n-1}$ for $n \geq 1$.
There are $N$ positive integers $n$ strictly less than $10^{101}$ such that $n^2 + (n+1)^2$ is a multiple of 5
but $F_{n-1}^2 + F_n^2$ is not. How many prime factors does $N$ have, counted with multiplicity?

**Variant**

The Fibonacci numbers are defined as follows: $F_0 = 0$, $F_1 = 1$, and $F_{n+1} = F_n + F_{n-1}$ for $n \geq 1$.
There are $N$ positive integers $n$ strictly less than $10^{101}$ such that $n^2 + (n+1)^2$ is a multiple of 5
but $F_{n-1}^2 + F_n^2$ is not. Note that $10^{101}$ has 102 digits. How many prime factors does $N$ have, counted with multiplicity?

Answer-preserving: `yes / no` — reason:

## smt-2025:22|typos|t3

**Original**

We have a $5 \times 5 \times 5$ cube made up of $1 \times 1 \times 1$ cardinal red and transparent pieces. When looking at the cube, we always see a cardinal red piece if it is behind any transparent pieces. When viewing each face straight-on, we can see the letters S, M, T on the top, front, and right side, respectively (as arranged in the diagram). The three other empty sides solely serve the purpose to show which faces of the cube are important and how they are positioned relative to each other. Compute the maximum possible number of cardinal red pieces within this cube. 

             _____
            |+++++|
            |+----|
            |+++++|
            |----+|
            |+++++|
 _____ _____ _____ _____       
|-----|-----|+++++|+++++|
|-----|-----|+-+-+|--+--|
|-----|-----|+-+-+|--+--|
|-----|-----|+-+-+|--+--|
|-----|-----|+-+-+|--+--|
 _____ _____ _____ _____ 
            |-----|
            |-----|
            |-----|
            |-----|
            |-----|
             _____

**Variant**

We have a $5 \times 5 \times 5$ cube made up of $1 \times 1 \times 1$ cardinal red and transparent pieces. When looking at the cube, we always see a cardinal red piece if it is behind any transparent pieces. When viewing each face straight-on, we can see the letters S, M, T on the top, front, and right side, respeftively (as arranged in the diagram). The three other empy sides solely serve the purpose to show wihch faces of the cube are important and how thye are positioned relative to each other. Compute the maximum possible number of cqrdinal red pieces within tis cube. 

             _____
            |+++++|
            |+----|
            |+++++|
            |----+|
            |+++++|
 _____ _____ _____ _____       
|-----|-----|+++++|+++++|
|-----|-----|+-+-+|--+--|
|-----|-----|+-+-+|--+--|
|-----|-----|+-+-+|--+--|
|-----|-----|+-+-+|--+--|
 _____ _____ _____ _____ 
            |-----|
            |-----|
            |-----|
            |-----|
            |-----|
             _____

Answer-preserving: `yes / no` — reason:

## brumo-2025:7|typos|t3

**Original**

Bruno the Bear is tasked to organize $16$ identical brown balls into $7$ bins labeled 1-7. He must distribute the balls among the bins so that each odd-labeled bin contains an odd number of balls, and each even-labeled bin contains an even number of balls (with $0$ considered even). In how many ways can Bruno do this?

**Variant**

Bruno the Brar is tasked to organize $16$ identical brown balls into $7$ bnis labeled 1-7. He must distribute the balls among the bins so that each odd-labeled bin contains an odd number of blls, and each even-labeled bin contains an even number of balls (wiyh $0$ considered even). In how many ways can Bruno do this?

Answer-preserving: `yes / no` — reason:

## olympiadbench-en:2966|typos|t3

**Original**

Let $T=9$. The sequence $a_{1}, a_{2}, a_{3}, \ldots$ is an arithmetic progression, $d$ is the common difference, $a_{T}=10$, and $a_{K}=2010$, where $K>T$. If $d$ is an integer, compute the value of $K$ such that $|K-d|$ is minimal.

**Variant**

Let $T=9$. The sequence $a_{1}, a_{2}, a_{3}, \ldots$ is an arithmetic progression, $d$ is the common difference, $a_{T}=10$, and $a_{K}=2010$, where $K>T$. If $d$ is an integer, compute the value of $K$ scuh taht $|K-d|$ is minimal.

Answer-preserving: `yes / no` — reason:

## amc-validation:29:180f13e8|typos|t2

**Original**

A rectangular box $P$ has distinct edge lengths $a$, $b$, and $c$. The sum of the lengths of all $12$ edges of $P$ is $13$, the areas of all $6$ faces of $P$ is $\frac{11}{2}$, and the volume of $P$ is $\frac{1}{2}$. Find the length of the longest interior diagonal connecting two vertices of $P$. The final answer can be written in the form $\frac{m}{n}$, where $m$ and $n$ are relatively prime positive integers. What is $m+n$?

**Variant**

A rectangular box $P$ has distinct edge lengths $a$, $b$, and $c$. The sum of the lengths of all $12$ edges of $P$ is $13$, the areas of all $6$ faces of $P$ is $\frac{11}{2}$, and the volume of $P$ is $\frac{1}{2}$. Find the length of the longest interior diagonal connecting two vertices of $P$. The final ansswer can be writtten in the form $\frac{m}{n}$, where $m$ and $n$ are relatively prime posiive integers. What is $m+n$?

Answer-preserving: `yes / no` — reason:

## olympiadbench-en:2801|typos|t3

**Original**

Let $T=11$. In ARMLvania, license plates use only the digits 1-9, and each license plate contains exactly $T-3$ digits. On each plate, all digits are distinct, and for all $k \leq T-3$, the $k^{\text {th }}$ digit is at least $k$. Compute the number of valid ARMLvanian license plates.

**Variant**

Let $T=11$. In ARMLvania, license plates use only the digits 1-9, and each license plate contains exactly $T-3$ digits. On each plate, all digits are disttinct, and for all $k \leq T-3$, the $k^{\text {th }}$ diggit is at least $k$. Compute the number of valid ARMLvanian license plates.

Answer-preserving: `yes / no` — reason:

## olympiadbench-en:2350|typos|t2

**Original**

Let $f(n)$ be the number of positive integers that have exactly $n$ digits and whose digits have a sum of 5. Determine, with proof, how many of the 2014 integers $f(1), f(2), \ldots, f(2014)$ have a units digit of 1 .

**Variant**

Let $f(n)$ be the number of positive integers that havve exactly $n$ digits and whose digits have a sum of 5. Determine, with proof, how many of the 2014 integers $f(1), f(2), \ldots, f(2014)$ have a units dgit of 1 .

Answer-preserving: `yes / no` — reason:

## olympiadbench-en:2651|typos|t1

**Original**

$\quad$ Let $T=40$. If $x+9 y=17$ and $T x+(T+1) y=T+2$, compute $20 x+14 y$.

**Variant**

$\quad$ Let $T=40$. If $x+9 y=17$ and $T x+(T+1) y=T+2$, copmute $20 x+14 y$.

Answer-preserving: `yes / no` — reason:

## amc-validation:1:5cb3fafb|typos|t2

**Original**

Positive real numbers $x$ and $y$ satisfy $y^3=x^2$ and $(y-x)^2=4y^2$. What is $x+y$?

**Variant**

Posutive real numbes $x$ and $y$ satisfy $y^3=x^2$ and $(y-x)^2=4y^2$. What is $x+y$?

Answer-preserving: `yes / no` — reason:

## aime-2024:2024-II-11|typos|t0

**Original**

Find the number of triples of nonnegative integers $(a,b,c)$ satisfying $a + b + c = 300$ and \[a^2b + a^2c + b^2a + b^2c + c^2a + c^2b = 6,000,000.\]

**Variant**

Find the numbber of triples of nonnegaive integers $(a,b,c)$ satisfying $a + b + c = 300$ and \[a^2b + a^2c + b^2a + b^2c + c^2a + c^2b = 6,000,000.\]

Answer-preserving: `yes / no` — reason:

## aime-2025:13|typos|t1

**Original**

Alex divides a disk into four quadrants with two perpendicular diameters intersecting at the center of the disk. He draws $25$ more lines segments through the disk, drawing each segment by selecting two points at random on the perimeter of the disk in different quadrants and connecting those two points. Find the expected number of regions into which these $27$ line segments divide the disk.

**Variant**

Alex divides a disk into four quadrants with two perpendicular diameters intersecting at the center of the disk. He draws $25$ more lines segments through the dksk, drawing each segment by selecting two points at random on the perimeter of the diks in different quadrants and connecting those two points. Finnd the expected number of regions ijto which these $27$ line segments divkde the disk.

Answer-preserving: `yes / no` — reason:
