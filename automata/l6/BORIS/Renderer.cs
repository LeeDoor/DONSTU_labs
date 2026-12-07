using System;
using System.Diagnostics;
using System.IO;
using System.Text;

namespace Boris;

public static class Renderer
{
    public static void Render(Automaton automaton, string name)
    {
        string dotPath = name + ".dot";
        string imagePath = name + ".png";
        using (StreamWriter stream = new StreamWriter(dotPath))
        {
            WriteDot(stream, automaton);
        }
        RenderPng(dotPath, imagePath);
    }

    private static void WriteDot(TextWriter outStream, Automaton automaton)
    {
        outStream.Write("digraph Automaton {\n");
        outStream.Write("  rankdir=LR;\n");
        outStream.Write("  node [shape=circle, fontname=\"Arial\"];\n");
        outStream.Write("  edge [fontname=\"Arial\"];\n");
        outStream.Write("  start [shape=point, label=\"\"];\n");
        outStream.Write("  start -> q");
        outStream.Write(automaton.Start);
        outStream.Write(";\n");
        for (int state = 0; state < automaton.StateCount; state++)
        {
            string shape = automaton.Finals.Contains(state) ? "doublecircle" : "circle";
            outStream.Write("  q");
            outStream.Write(state);
            outStream.Write(" [shape=");
            outStream.Write(shape);
            outStream.Write(", label=\"q");
            outStream.Write(state);
            outStream.Write("\"];\n");
        }
        foreach (Transition transition in automaton.Transitions)
        {
            outStream.Write("  q");
            outStream.Write(transition.From);
            outStream.Write(" -> q");
            outStream.Write(transition.To);
            outStream.Write(" [label=\"");
            outStream.Write(EscapeDot(transition.Symbol));
            outStream.Write("\"];\n");
        }
        outStream.Write("}\n");
    }

    private static string EscapeDot(string text)
    {
        StringBuilder escaped = new StringBuilder();
        foreach (char character in text)
        {
            if (character == '\\' || character == '"')
            {
                escaped.Append('\\');
            }
            escaped.Append(character);
        }
        return escaped.ToString();
    }

    private static void RenderPng(string dotPath, string imagePath)
    {
        ProcessStartInfo startInfo = new ProcessStartInfo();
        startInfo.FileName = "dot";
        startInfo.UseShellExecute = false;
        startInfo.ArgumentList.Add("-Tpng");
        startInfo.ArgumentList.Add(dotPath);
        startInfo.ArgumentList.Add("-o");
        startInfo.ArgumentList.Add(imagePath);
        using (Process process = Process.Start(startInfo))
        {
            process.WaitForExit();
            if (process.ExitCode != 0)
            {
                throw new InvalidOperationException("Graphviz failed to create " + imagePath);
            }
        }
    }
}
