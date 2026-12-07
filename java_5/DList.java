import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.List;
import java.util.Objects;

public final class DList<T1, T2> {
    private final List<T1> values = new ArrayList<>();
    private final List<List<List<T2>>> associations = new ArrayList<>();

    public void add(T1 value, Collection<? extends List<? extends T2>> associatedLists) {
        if (associatedLists == null) {
            throw new IllegalArgumentException("associatedLists must not be null");
        }
        List<List<T2>> copiedLists = new ArrayList<>();
        for (List<? extends T2> list : associatedLists) {
            copiedLists.add(new ArrayList<>(list));
        }
        values.add(value);
        associations.add(copiedLists);
    }

    public T1 getValue(int index) {
        return values.get(index);
    }

    public List<List<T2>> getAssociated(int index) {
        return immutableCopy(associations.get(index));
    }

    public List<List<T2>> getAssociatedByValue(T1 value) {
        int index = indexOf(value);
        if (index < 0) {
            throw new IllegalArgumentException("No entry for value: " + value);
        }
        return getAssociated(index);
    }

    public Pair<T1, List<List<T2>>> removeAt(int index) {
        T1 value = values.remove(index);
        List<List<T2>> associated = associations.remove(index);
        return new Pair<>(value, immutableCopy(associated));
    }

    public Pair<T1, List<List<T2>>> removeByValue(T1 value) {
        int index = indexOf(value);
        if (index < 0) {
            throw new IllegalArgumentException("No entry for value: " + value);
        }
        return removeAt(index);
    }

    public int indexOf(T1 value) {
        for (int i = 0; i < values.size(); i++) {
            if (Objects.equals(values.get(i), value)) {
                return i;
            }
        }
        return -1;
    }

    public int size() {
        return values.size();
    }

    public boolean isEmpty() {
        return values.isEmpty();
    }

    public void clear() {
        values.clear();
        associations.clear();
    }

    private List<List<T2>> immutableCopy(List<List<T2>> lists) {
        List<List<T2>> copy = new ArrayList<>();
        for (List<T2> list : lists) {
            copy.add(Collections.unmodifiableList(new ArrayList<>(list)));
        }
        return Collections.unmodifiableList(copy);
    }
}
