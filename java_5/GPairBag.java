public final class GPairBag<T, U> {
    private final PairBag pairs;

    public GPairBag(int capacity) {
        pairs = new PairBag(capacity);
    }

    public void add(Pair<T, U> pair) {
        pairs.add(pair);
    }

    public Pair<T, U> remove() {
        return cast(pairs.remove());
    }

    public Pair<T, U> get() {
        Pair<?, ?> pair = pairs.get();
        Pair<T, U> p2 = new Pair<T,U>(pair.first, pair.second);
        return p2;
    }

    public int size() {
        return pairs.size();
    }

    public boolean isEmpty() {
        return pairs.isEmpty();
    }
}
